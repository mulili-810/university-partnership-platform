"""用户相关接口：作者选项、管理员用户列表/审核。"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session

from ..core.constants import AUDIT_APPROVED, ROLE_ADMIN, ROLE_STUDENT, ROLE_TEACHER, USER_STATUS_NORMAL
from ..core.response import success
from ..core.security import get_current_user, require_role
from ..database import get_db
from ..models.user import SysUser
from ..schemas.user import AdminPasswordResetIn, AdminUserUpdateIn, UserAuditIn, UserOut
from ..services import user_service

router = APIRouter(tags=["users"])


@router.get("/api/users/options")
def user_options(
    keyword: str | None = None,
    user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """作者选择下拉：返回审核通过的教师/学生。"""
    q = db.query(SysUser).filter(
        SysUser.audit_status == AUDIT_APPROVED,
        SysUser.status == USER_STATUS_NORMAL,
        SysUser.role.in_([ROLE_TEACHER, ROLE_STUDENT]),
    )
    if keyword:
        q = q.filter(or_(SysUser.real_name.contains(keyword), SysUser.username.contains(keyword)))
    items = q.order_by(SysUser.id).limit(50).all()
    return success(
        [
            {"id": u.id, "real_name": u.real_name, "username": u.username, "role": u.role}
            for u in items
        ]
    )


@router.get("/api/admin/users")
def list_users(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    user_id: int | None = Query(None, gt=0),
    audit_status: str | None = None,
    role: str | None = None,
    keyword: str | None = None,
    admin=Depends(require_role(ROLE_ADMIN)),
    db: Session = Depends(get_db),
):
    total, items = user_service.list_users(db, page, size, audit_status, role, keyword, user_id)
    return success(
        {
            "total": total,
            "items": [UserOut.model_validate(u).model_dump(mode="json") for u in items],
        }
    )


@router.post("/api/admin/users/{user_id}/audit")
def audit_user(
    user_id: int,
    data: UserAuditIn,
    admin=Depends(require_role(ROLE_ADMIN)),
    db: Session = Depends(get_db),
):
    user = user_service.audit_user(db, user_id, data.result, data.remark, admin, data.expected_audit_round)
    return success(UserOut.model_validate(user).model_dump(mode="json"), "审核完成")


@router.put("/api/admin/users/{user_id}")
def update_user(
    user_id: int,
    data: AdminUserUpdateIn,
    admin=Depends(require_role(ROLE_ADMIN)),
    db: Session = Depends(get_db),
):
    """管理员修改用户信息（姓名/手机号/邮箱/角色/状态）。"""
    user = user_service.admin_update_user(db, user_id, data, admin)
    return success(UserOut.model_validate(user).model_dump(mode="json"), "已更新")


@router.post("/api/admin/users/{user_id}/password")
def reset_user_password(
    user_id: int,
    data: AdminPasswordResetIn,
    admin=Depends(require_role(ROLE_ADMIN)),
    db: Session = Depends(get_db),
):
    """管理员重置用户密码。"""
    user = user_service.admin_reset_password(db, user_id, data.new_password, admin)
    return success({"id": user.id, "username": user.username}, "密码已重置")

@router.get('/api/admin/users/{user_id}/audit-organization')
def review_organization(user_id:int,admin=Depends(require_role(ROLE_ADMIN)),db:Session=Depends(get_db)):
    from ..models import Organization
    from ..schemas.organization import OrganizationFullOut
    from fastapi import HTTPException
    u=db.get(SysUser,user_id)
    if not u:raise HTTPException(404,'用户不存在')
    org=db.get(Organization,u.requested_org_id) if u.requested_org_id else None
    return success(OrganizationFullOut.model_validate(org).model_dump(mode='json') if org else None)
