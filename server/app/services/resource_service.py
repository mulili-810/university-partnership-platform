"""合作资源业务：发布、修改、查询、详情、本人资源管理。"""
from fastapi import HTTPException
from sqlalchemy.orm import Session

from ..core.codegen import gen_resource_code
from ..core.constants import (
    ALL_RESOURCE_STATUS,
    ALL_RESOURCE_TYPES,
    ORG_STATUS_NORMAL,
    RESOURCE_STATUS_PUBLISHED,
    RESOURCE_TYPE_LABELS,
    ROLE_ADMIN,
    ROLE_LIAISON,
)
from ..models.cooperation_application import CooperationApplication
from ..models.cooperation_resource import CooperationResource
from ..models.organization import Organization
from ..models.organization_member import OrganizationMember
from ..models.user import SysUser
from ..schemas.resource import ResourceCreateIn, ResourceUpdateIn
from .log_service import add_operation_log


def serialize_resource(db: Session, r: CooperationResource) -> dict:
    org = db.get(Organization, r.organization_id)
    pub = db.get(SysUser, r.publish_user_id)
    return {
        "id": r.id,
        "resource_code": r.resource_code,
        "organization_id": r.organization_id,
        "organization_name": org.organization_name if org else None,
        "resource_type": r.resource_type,
        "title": r.title,
        "description": r.description,
        "requirements": r.requirements,
        "publish_user_id": r.publish_user_id,
        "publish_user_name": pub.real_name if pub else None,
        "status": r.status,
        "created_at": r.created_at,
        "updated_at": r.updated_at,
    }


def create_resource(db: Session, user: SysUser, data: ResourceCreateIn) -> CooperationResource:
    if user.role != ROLE_LIAISON:
        raise HTTPException(status_code=403, detail="仅合作单位联络员可发布合作资源")
    if data.resource_type not in ALL_RESOURCE_TYPES:
        raise HTTPException(status_code=400, detail="资源类型非法")
    member = db.query(OrganizationMember).filter(OrganizationMember.user_id == user.id).first()
    if member is None:
        raise HTTPException(status_code=403, detail="您尚未关联合作单位，无法发布资源")
    org = db.get(Organization, member.organization_id)
    if org is None or org.status != ORG_STATUS_NORMAL:
        raise HTTPException(status_code=403, detail="所属单位不可用")
    r = CooperationResource(
        resource_code=gen_resource_code(),
        organization_id=org.id,
        resource_type=data.resource_type,
        title=data.title,
        description=data.description,
        requirements=data.requirements,
        publish_user_id=user.id,
        status=RESOURCE_STATUS_PUBLISHED,
    )
    db.add(r)
    db.flush()
    add_operation_log(db, user, "PUBLISH_RESOURCE", f"发布合作资源：{r.title}", "resource", r.id)
    db.commit()
    db.refresh(r)
    return r


def list_resources(db: Session, page: int, size: int, resource_type: str | None, keyword: str | None):
    # 仅展示状态为已发布且所属单位未禁用的资源
    q = (
        db.query(CooperationResource)
        .join(Organization, CooperationResource.organization_id == Organization.id)
        .filter(
            CooperationResource.status == RESOURCE_STATUS_PUBLISHED,
            Organization.status == ORG_STATUS_NORMAL,
        )
    )
    if resource_type:
        q = q.filter(CooperationResource.resource_type == resource_type)
    if keyword:
        q = q.filter(CooperationResource.title.contains(keyword))
    total = q.count()
    items = q.order_by(CooperationResource.id.desc()).offset((page - 1) * size).limit(size).all()
    return total, items


def get_resource(db: Session, resource_id: int, user: SysUser) -> CooperationResource:
    r = db.get(CooperationResource, resource_id)
    if r is None:
        raise HTTPException(status_code=404, detail="资源不存在")
    # 管理员、发布者本人可查看任意状态的资源
    if user.role == ROLE_ADMIN or r.publish_user_id == user.id:
        return r
    # 普通用户仅可查看「已发布且所属单位未禁用」的资源，否则视为不存在（不暴露资源存在性）
    if r.status != RESOURCE_STATUS_PUBLISHED:
        raise HTTPException(status_code=404, detail="资源不存在或已下架")
    org = db.get(Organization, r.organization_id)
    if org is None or org.status != ORG_STATUS_NORMAL:
        raise HTTPException(status_code=404, detail="资源不存在或所属单位不可用")
    return r


def _check_owner(db: Session, r: CooperationResource, user: SysUser) -> None:
    if user.role != ROLE_ADMIN and r.publish_user_id != user.id:
        raise HTTPException(status_code=403, detail="只能操作本人发布的资源")


def update_resource(db: Session, resource_id: int, user: SysUser, data: ResourceUpdateIn) -> CooperationResource:
    r = db.get(CooperationResource, resource_id)
    if r is None:
        raise HTTPException(status_code=404, detail="资源不存在")
    _check_owner(db, r, user)
    payload = data.model_dump(exclude_unset=True)
    if "resource_type" in payload and payload["resource_type"] not in ALL_RESOURCE_TYPES:
        raise HTTPException(status_code=400, detail="资源类型非法")
    if "status" in payload and payload["status"] not in ALL_RESOURCE_STATUS:
        raise HTTPException(status_code=400, detail="资源状态非法")
    for k, v in payload.items():
        setattr(r, k, v)
    add_operation_log(db, user, "UPDATE_RESOURCE", f"修改合作资源：{r.title}", "resource", r.id)
    db.commit()
    db.refresh(r)
    return r


def delete_resource(db: Session, resource_id: int, user: SysUser) -> None:
    r = db.get(CooperationResource, resource_id)
    if r is None:
        raise HTTPException(status_code=404, detail="资源不存在")
    _check_owner(db, r, user)
    # 已有申请记录的资源禁止物理删除（避免外键冲突），改为下架即可
    has_app = (
        db.query(CooperationApplication.id)
        .filter(CooperationApplication.resource_id == resource_id)
        .first()
    )
    if has_app is not None:
        raise HTTPException(status_code=400, detail="该资源已有合作申请，无法删除，请改为下架（暂停/结束）")
    db.delete(r)
    add_operation_log(db, user, "DELETE_RESOURCE", f"删除合作资源：{r.title}", "resource", r.id)
    db.commit()


def list_my_resources(db: Session, user: SysUser, page: int, size: int):
    q = db.query(CooperationResource).filter(CooperationResource.publish_user_id == user.id)
    total = q.count()
    items = q.order_by(CooperationResource.id.desc()).offset((page - 1) * size).limit(size).all()
    return total, items


def list_resource_types():
    return [{"value": k, "label": v} for k, v in RESOURCE_TYPE_LABELS.items()]
