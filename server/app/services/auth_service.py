"""认证业务：注册、登录。"""
from fastapi import HTTPException
from sqlalchemy.orm import Session

from ..core.codegen import gen_org_code, gen_user_code
from ..core.constants import (
    AUDIT_APPROVED, AUDIT_PENDING,
    ORG_STATUS_NORMAL,
    ROLE_LIAISON,
    ROLE_STUDENT,
    ROLE_TEACHER,
    USER_STATUS_NORMAL,
)
from ..core.security import create_token, hash_password, verify_password
from ..core.validation import find_sensitive_word
from ..models.organization import Organization
from ..models.organization_member import OrganizationMember
from ..models.user import SysUser
from ..schemas.user import UserLogin, UserRegister


def register(db: Session, data: UserRegister) -> SysUser:
    if data.role not in (ROLE_TEACHER, ROLE_STUDENT, ROLE_LIAISON):
        raise HTTPException(status_code=400, detail="不允许注册该角色")
    if db.query(SysUser).filter(SysUser.username == data.username).first():
        raise HTTPException(status_code=400, detail="该账号已被注册")
    bad_word = find_sensitive_word(data.username) or find_sensitive_word(data.real_name)
    if bad_word:
        raise HTTPException(status_code=400, detail=f"包含敏感词「{bad_word}」，请修改后重新提交")
    if data.role == ROLE_LIAISON and (not data.organization_name or not data.organization_type):
        raise HTTPException(status_code=400, detail="联络员注册需填写单位名称与单位类型")

    # 格式预检通过后仍须人工审核。
    user = SysUser(
        user_code=gen_user_code(),
        username=data.username,
        password_hash=hash_password(data.password),
        real_name=data.real_name,
        role=data.role,
        phone=data.phone,
        email=data.email,
        status=USER_STATUS_NORMAL,
        audit_status=AUDIT_PENDING,
        audit_remark="系统预检通过，等待管理员审核",
    )
    db.add(user)
    db.flush()

    if data.role == ROLE_LIAISON:
        # 同名单位申请加入，审批通过前不建立成员关系。
        org = db.query(Organization).filter(Organization.organization_name == data.organization_name).first()
        if org is None:
            org = Organization(
                organization_code=gen_org_code(), organization_name=data.organization_name,
                organization_type=data.organization_type, address=data.address,
                introduction=data.introduction, public_phone=data.public_phone,
                private_phone=data.private_phone, contact_name=data.contact_name,
                contact_phone=data.contact_phone, status='NORMAL')
            db.add(org)
            db.flush()
        user.requested_org_id = org.id

    db.commit()
    db.refresh(user)
    return user


def login(db: Session, data: UserLogin):
    user = db.query(SysUser).filter(SysUser.username == data.username).first()
    if user is None or not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=400, detail="账号或密码错误")
    if user.status != USER_STATUS_NORMAL:
        raise HTTPException(status_code=403, detail="账号已被禁用")
    token = create_token(user.id, user.role, user.username, user.token_version)
    return token, user
