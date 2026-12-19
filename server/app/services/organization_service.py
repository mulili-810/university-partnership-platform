"""合作单位业务：列表、详情、维护（含联系方式权限脱敏）。"""
from fastapi import HTTPException
from sqlalchemy.orm import Session

from ..core.constants import ORG_STATUS_NORMAL, ORG_TYPE_LABELS, ROLE_ADMIN, ROLE_LIAISON
from ..models.organization import Organization
from ..models.organization_member import OrganizationMember
from ..models.user import SysUser
from ..schemas.organization import OrganizationUpdateIn


def list_organizations(
    db: Session,
    page: int,
    size: int,
    org_type: str | None,
    keyword: str | None,
):
    q = db.query(Organization).filter(Organization.status == ORG_STATUS_NORMAL, approved_org_exists())
    if org_type:
        q = q.filter(Organization.organization_type == org_type)
    if keyword:
        q = q.filter(Organization.organization_name.contains(keyword))
    total = q.count()
    items = q.order_by(Organization.id.desc()).offset((page - 1) * size).limit(size).all()
    return total, items


def can_view_full(db: Session, org_id: int, user: SysUser) -> bool:
    """判断当前用户能否查看该单位受保护联系方式。"""
    if user.role == ROLE_ADMIN:
        return True
    if user.role == ROLE_LIAISON:
        member = (
            db.query(OrganizationMember)
            .filter(
                OrganizationMember.user_id == user.id,
                OrganizationMember.organization_id == org_id,
            )
            .first()
        )
        return member is not None
    return False


def get_organization(db: Session, org_id: int, user: SysUser):
    org = db.get(Organization, org_id)
    if org is None:
        raise HTTPException(status_code=404, detail="单位不存在")
    full = can_view_full(db, org_id, user)
    if not full and (org.status != ORG_STATUS_NORMAL or not db.query(Organization.id).filter(Organization.id==org.id, approved_org_exists()).first()):
        raise HTTPException(status_code=404, detail="单位不存在或尚未开放")
    return org, full


def update_organization(
    db: Session,
    org_id: int,
    user: SysUser,
    data: OrganizationUpdateIn,
) -> Organization:
    org = db.get(Organization, org_id)
    if org is None:
        raise HTTPException(status_code=404, detail="单位不存在")
    if user.role != ROLE_ADMIN:
        if user.role != ROLE_LIAISON:
            raise HTTPException(status_code=403, detail="无权限维护单位信息")
        member = (
            db.query(OrganizationMember)
            .filter(
                OrganizationMember.user_id == user.id,
                OrganizationMember.organization_id == org_id,
            )
            .first()
        )
        if member is None:
            raise HTTPException(status_code=403, detail="只能维护本单位信息")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(org, k, v)
    db.commit()
    db.refresh(org)
    return org


def list_types():
    return [{"value": k, "label": v} for k, v in ORG_TYPE_LABELS.items()]

def approved_org_exists():
    from sqlalchemy import select
    return select(OrganizationMember.id).join(SysUser,SysUser.id==OrganizationMember.user_id).where(
        OrganizationMember.organization_id==Organization.id, SysUser.role=='LIAISON',
        SysUser.status=='NORMAL',SysUser.audit_status=='APPROVED').exists()
