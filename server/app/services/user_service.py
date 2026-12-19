"""用户业务：列表、审核、本人信息维护、重新提交审核。"""
from fastapi import HTTPException
from sqlalchemy import or_
from sqlalchemy.orm import Session

from ..core.constants import (
    AUDIT_APPROVED,
    AUDIT_PENDING,
    AUDIT_REJECTED,
    ORG_STATUS_DISABLED,
    ORG_STATUS_NORMAL,
    ROLE_ADMIN,
    ROLE_LIAISON,
    USER_STATUS_DISABLED,
    USER_STATUS_NORMAL,
)
from ..core.security import hash_password
from ..models.organization import Organization
from ..models.organization_member import OrganizationMember
from ..models.user import SysUser
from ..schemas.user import AdminPasswordResetIn, AdminUserUpdateIn, ProfileUpdateIn
from .log_service import add_operation_log


def list_users(
    db: Session,
    page: int,
    size: int,
    audit_status: str | None,
    role: str | None,
    keyword: str | None,
    user_id: int | None = None,
):
    q = db.query(SysUser)
    if user_id:
        q=q.filter(SysUser.id==user_id)
    if audit_status:
        q = q.filter(SysUser.audit_status == audit_status)
    if role:
        q = q.filter(SysUser.role == role)
    if keyword:
        q = q.filter(or_(SysUser.username.contains(keyword), SysUser.real_name.contains(keyword)))
    total = q.count()
    items = q.order_by(SysUser.id.desc()).offset((page - 1) * size).limit(size).all()
    return total, items


def audit_user(db: Session, user_id: int, result: str, remark: str | None, admin: SysUser | None = None, expected_audit_round: int | None = None) -> SysUser:
    user = db.query(SysUser).filter(SysUser.id == user_id).populate_existing().with_for_update().first()
    if user is None:
        raise HTTPException(status_code=404, detail="用户不存在")
    if result not in (AUDIT_APPROVED, AUDIT_REJECTED):
        raise HTTPException(status_code=400, detail="审核结果非法")
    if user.role == ROLE_ADMIN:
        raise HTTPException(status_code=400, detail='管理员账号不能通过注册审核接口修改')
    if user.audit_status != AUDIT_PENDING or (expected_audit_round is not None and user.audit_round!=expected_audit_round):
        raise HTTPException(status_code=409, detail="审核资料或状态已变更，请刷新后重新审核")
    user.audit_status = result
    user.audit_remark = remark
    if user.role == ROLE_LIAISON and result == AUDIT_APPROVED and user.requested_org_id:
        member = db.query(OrganizationMember).filter(OrganizationMember.user_id == user.id).first()
        if member is None:
            db.add(OrganizationMember(organization_id=user.requested_org_id, user_id=user.id, member_role=ROLE_LIAISON))
    from ..models.notification import AdminNotification
    db.query(AdminNotification).filter(AdminNotification.subject_id == user.id,
        AdminNotification.audit_round == user.audit_round).update({'resolved':True}, synchronize_session=False)
    add_operation_log(db, admin, "AUDIT_USER", f"审核用户：{user.real_name}（{result}）", "user", user.id)
    db.commit()
    db.refresh(user)
    return user


def update_profile(db: Session, user: SysUser, data: ProfileUpdateIn) -> SysUser:
    user=db.query(SysUser).filter_by(id=user.id).populate_existing().with_for_update().one()
    if user.audit_status==AUDIT_PENDING and any(getattr(user,k)!=v for k,v in data.model_dump(exclude_unset=True).items()):
        user.audit_round+=1
        from ..core.time import utcnow
        user.audit_submitted_at=utcnow()
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(user, k, v)
    db.commit()
    db.refresh(user)
    return user


def resubmit_audit(db: Session, user: SysUser) -> SysUser:
    user=db.query(SysUser).filter_by(id=user.id).populate_existing().with_for_update().one()
    if user.audit_status != AUDIT_REJECTED:
        raise HTTPException(status_code=400, detail="当前状态无需重新提交审核")
    from ..schemas.user import ProfileUpdateIn
    from ..schemas.organization import OrganizationUpdateIn
    from pydantic import ValidationError
    try:
        ProfileUpdateIn(real_name=user.real_name,phone=user.phone,email=user.email)
        if user.role==ROLE_LIAISON:
            org=db.get(Organization,user.requested_org_id) if user.requested_org_id else None
            if org is None: raise HTTPException(400,'请补充合作单位资料')
            OrganizationUpdateIn(organization_name=org.organization_name,organization_type=org.organization_type,
                address=org.address,introduction=org.introduction,contact_name=org.contact_name,
                contact_phone=org.contact_phone,private_phone=org.private_phone,public_phone=org.public_phone)
    except ValidationError:
        raise HTTPException(422,'系统预检未通过，请先更正本人或单位资料') from None
    from ..core.time import utcnow
    user.audit_round += 1
    user.audit_submitted_at = utcnow()
    user.audit_status = AUDIT_PENDING
    user.audit_remark = None
    db.commit()
    db.refresh(user)
    return user


def admin_update_user(db: Session, user_id: int, data: AdminUserUpdateIn, admin: SysUser | None = None) -> SysUser:
    """管理员修改用户信息（姓名/手机号/邮箱/角色/状态），并记录操作日志。"""
    user = db.query(SysUser).filter(SysUser.id == user_id).populate_existing().with_for_update().first()
    if user is None:
        raise HTTPException(status_code=404, detail="用户不存在")
    payload = data.model_dump(exclude_unset=True)
    if not payload:
        raise HTTPException(status_code=400, detail="无更新内容")

    # 自我保护：管理员不能改自己的角色，也不能禁用自己的账号
    if admin is not None and user.id == admin.id:
        if "role" in payload and payload["role"] != admin.role:
            raise HTTPException(status_code=400, detail="不能修改自己的角色")
        if "status" in payload and payload["status"] != USER_STATUS_NORMAL:
            raise HTTPException(status_code=400, detail="不能禁用自己的账号")

    # 不能通过该接口授予管理员角色（管理员只能由初始化/数据库层维护）
    if payload.get("role") == ROLE_ADMIN:
        raise HTTPException(status_code=400, detail="不能将用户设置为管理员")
    if 'role' in payload and payload['role']!=user.role:
        from ..models import CooperationResource, ResearchAchievement, AchievementAuthor
        if db.query(OrganizationMember).filter_by(user_id=user.id).first() or db.query(CooperationResource).filter_by(publish_user_id=user.id).first():
            raise HTTPException(400,'用户已有单位关联或合作资源，请先通过专用流程移交后再变更角色')
        if payload['role']=='LIAISON' and (db.query(ResearchAchievement).filter_by(publish_user_id=user.id).first() or db.query(AchievementAuthor).filter_by(user_id=user.id).first()):
            raise HTTPException(400,'用户已有科研成果署名，不能直接变更为联络员')
    # 改为联络员前需已关联合作单位
    if payload.get("role") == ROLE_LIAISON and user.role != ROLE_LIAISON:
        has_org = db.query(OrganizationMember).filter(OrganizationMember.user_id == user.id).first()
        if has_org is None:
            raise HTTPException(status_code=400, detail="该用户未关联合作单位，无法设置为联络员")

    if user.role == ROLE_ADMIN and (payload.get("role", ROLE_ADMIN) != ROLE_ADMIN or payload.get("status", USER_STATUS_NORMAL) != USER_STATUS_NORMAL):
        raise HTTPException(status_code=400, detail="管理员账号请通过专用运维流程维护")
    for k, v in payload.items():
        setattr(user, k, v)
    add_operation_log(db, admin, "UPDATE_USER", f"修改用户信息：{user.real_name}", "user", user.id)
    db.commit()
    db.refresh(user)
    return user


def admin_reset_password(db: Session, user_id: int, new_password: str, admin: SysUser | None = None) -> SysUser:
    """管理员重置用户密码，并记录操作日志。"""
    user = db.query(SysUser).filter(SysUser.id == user_id).populate_existing().with_for_update().first()
    if user is None:
        raise HTTPException(status_code=404, detail="用户不存在")
    user.password_hash = hash_password(new_password)
    user.token_version += 1
    user.must_change_password = True
    add_operation_log(db, admin, "RESET_PASSWORD", f"重置用户密码：{user.real_name}", "user", user.id)
    db.commit()
    db.refresh(user)
    return user
