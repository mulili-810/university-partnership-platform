"""认证接口：注册、登录、当前用户、个人信息维护、重新提交审核。"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..core.response import success
from ..core.security import get_login_user
from ..database import get_db
from ..models.user import SysUser
from ..schemas.user import ProfileUpdateIn, UserLogin, UserOut, UserRegister
from ..services import auth_service, user_service

router = APIRouter(tags=["auth"])


@router.post("/api/auth/register")
def register(data: UserRegister, db: Session = Depends(get_db)):
    user = auth_service.register(db, data)
    return success(UserOut.model_validate(user).model_dump(mode="json"), "系统预检通过，已提交管理员审核")


@router.post("/api/auth/login")
def login(data: UserLogin, db: Session = Depends(get_db)):
    token, user = auth_service.login(db, data)
    return success(
        {"token": token, "user": UserOut.model_validate(user).model_dump(mode="json")},
        "登录成功",
    )


@router.get("/api/auth/me")
def me(user: SysUser = Depends(get_login_user)):
    return success(UserOut.model_validate(user).model_dump(mode="json"))


@router.put("/api/user/profile")
def update_profile(
    data: ProfileUpdateIn,
    user: SysUser = Depends(get_login_user),
    db: Session = Depends(get_db),
):
    user = user_service.update_profile(db, user, data)
    return success(UserOut.model_validate(user).model_dump(mode="json"), "保存成功")


@router.post("/api/user/resubmit")
def resubmit(user: SysUser = Depends(get_login_user), db: Session = Depends(get_db)):
    user = user_service.resubmit_audit(db, user)
    return success(UserOut.model_validate(user).model_dump(mode="json"), "已重新提交审核")

from ..schemas.password import PasswordChangeIn
from ..core.security import verify_password, hash_password
from fastapi import HTTPException

@router.post('/api/user/password')
def change_password(data: PasswordChangeIn, user=Depends(get_login_user), db: Session=Depends(get_db)):
    if not verify_password(data.old_password, user.password_hash):
        raise HTTPException(status_code=400, detail='旧密码不正确')
    if data.old_password == data.new_password:
        raise HTTPException(status_code=400, detail='新密码不能与旧密码相同')
    user.password_hash = hash_password(data.new_password)
    user.token_version += 1
    user.must_change_password = False
    db.commit()
    return success(None, '密码已修改，请重新登录')

from ..schemas.organization import OrganizationUpdateIn, OrganizationFullOut, OrganizationPublicOut
from ..models import Organization, OrganizationMember

@router.get('/api/user/audit-organization')
def audit_org(user=Depends(get_login_user),db:Session=Depends(get_db)):
    if user.role!='LIAISON' or not user.requested_org_id:
        return success(None)
    org=db.get(Organization,user.requested_org_id)
    if org is None: raise HTTPException(404,'申请单位不存在')
    joined=db.query(OrganizationMember).filter_by(organization_id=org.id).first()
    schema=OrganizationPublicOut if joined else OrganizationFullOut
    return success({'editable':not bool(joined) and user.audit_status in ('PENDING','REJECTED'),
                    'organization':schema.model_validate(org).model_dump(mode='json')})

@router.put('/api/user/audit-organization')
def update_audit_org(data:OrganizationUpdateIn,user=Depends(get_login_user),db:Session=Depends(get_db)):
    if user.role!='LIAISON' or not user.requested_org_id or user.audit_status not in ('PENDING','REJECTED'):
        raise HTTPException(403,'无权修改审核资料')
    user=db.query(SysUser).filter_by(id=user.id).populate_existing().with_for_update().one()
    if user.audit_status not in ('PENDING','REJECTED'):
        raise HTTPException(409,'审核状态已变更，请刷新')
    org=db.query(Organization).filter_by(id=user.requested_org_id).with_for_update().first()
    if not org or db.query(OrganizationMember).filter_by(organization_id=org.id).first():
        raise HTTPException(403,'加入已有单位时不能修改该单位资料，请联系管理员')
    for k,v in data.model_dump(exclude_unset=True).items():setattr(org,k,v)
    if user.audit_status=='PENDING':
        from ..core.time import utcnow
        user.audit_round+=1; user.audit_submitted_at=utcnow()
    db.commit()
    return success(None,'审核资料已更新，请刷新审核状态')
