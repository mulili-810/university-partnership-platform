"""安全模块：密码哈希、JWT 签发/校验、当前用户与角色权限依赖。"""
from datetime import datetime, timedelta
from .time import utcnow
from typing import Optional

import bcrypt
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from ..config import settings
from ..database import get_db
from ..models.user import SysUser
from .constants import AUDIT_APPROVED, USER_STATUS_NORMAL


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt(rounds=12)).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
    except ValueError:
        return False


def create_token(user_id: int, role: str, username: str, token_version: int = 0) -> str:
    payload = {
        "user_id": user_id,
        "token_version": token_version,
        "role": role,
        "username": username,
        "exp": utcnow() + timedelta(minutes=settings.jwt_expire_minutes),
    }
    token = jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)
    # PyJWT 2.x 返回 str，1.x 及部分第三方 jwt 包返回 bytes，这里统一转成 str 防止 JSON 序列化失败
    return token if isinstance(token, str) else token.decode("utf-8")


def decode_token(token: str) -> dict:
    return jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])


_bearer = HTTPBearer(auto_error=False)


def _resolve_user(
    credentials: Optional[HTTPAuthorizationCredentials],
    db: Session,
) -> SysUser:
    if credentials is None:
        raise HTTPException(status_code=401, detail="未登录或缺少凭证")
    try:
        payload = decode_token(credentials.credentials)
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="登录已过期，请重新登录")
    user = db.get(SysUser, payload.get("user_id"))
    if user is None:
        raise HTTPException(status_code=401, detail="用户不存在")
    if user.status != USER_STATUS_NORMAL:
        raise HTTPException(status_code=403, detail="账号已被禁用")
    if payload.get("token_version") != user.token_version:
        raise HTTPException(status_code=401, detail="登录凭证已失效，请重新登录")
    return user


def get_login_user(
    credentials: HTTPAuthorizationCredentials = Depends(_bearer),
    db: Session = Depends(get_db),
) -> SysUser:
    """仅要求已登录（待审核用户也可访问，用于查询本人审核状态）。"""
    return _resolve_user(credentials, db)


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(_bearer),
    db: Session = Depends(get_db),
) -> SysUser:
    """要求已登录且审核通过（正常业务接口使用）。"""
    user = _resolve_user(credentials, db)
    if user.must_change_password:
        raise HTTPException(status_code=403, detail="请先修改初始密码")
    if user.audit_status != AUDIT_APPROVED:
        raise HTTPException(status_code=403, detail="账号待审核或审核未通过")
    return user


def require_role(*roles: str):
    """角色权限依赖：要求当前用户属于指定角色之一。"""

    def dep(user: SysUser = Depends(get_current_user)) -> SysUser:
        if user.role not in roles:
            raise HTTPException(status_code=403, detail="无权限执行该操作")
        return user

    return dep
