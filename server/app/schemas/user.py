from ..core.input_rules import InputRules
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

from ..core.constants import ALL_ROLES, USER_STATUS_DISABLED, USER_STATUS_NORMAL
from ..core.validation import (
    EMAIL_RE,
    ORG_NAME_MAX,
    ORG_NAME_MIN,
    PASSWORD_RE,
    PHONE_RE,
    PURE_NUMBER_RE,
    PURE_SYMBOL_RE,
    REAL_NAME_MAX,
    REAL_NAME_MIN,
    USERNAME_RE,
)


class UserRegister(InputRules, BaseModel):
    username: str = Field(...)
    password: str = Field(...)
    real_name: str = Field(...)
    role: str = Field(..., description="TEACHER/STUDENT/LIAISON")
    phone: str = Field(..., description="11位手机号")
    email: Optional[str] = None
    # 联络员附加单位资料（仅 LIAISON 必填）
    organization_name: Optional[str] = None
    organization_type: Optional[str] = None
    address: Optional[str] = None
    introduction: Optional[str] = None
    public_phone: Optional[str] = None
    private_phone: Optional[str] = None
    contact_name: Optional[str] = None
    contact_phone: Optional[str] = None

    @field_validator("username")
    @classmethod
    def _check_username(cls, v: str) -> str:
        if not USERNAME_RE.match(v or ""):
            raise ValueError("账号需为3-20位字母、数字或下划线")
        return v

    @field_validator("password")
    @classmethod
    def _check_password(cls, v: str) -> str:
        if not PASSWORD_RE.match(v or ""):
            raise ValueError("密码需至少6位且同时包含字母和数字")
        return v

    @field_validator("phone")
    @classmethod
    def _check_phone(cls, v: str) -> str:
        if not PHONE_RE.match(v or ""):
            raise ValueError("手机号需为11位有效手机号")
        return v

    @field_validator("email")
    @classmethod
    def _check_email(cls, v: Optional[str]) -> Optional[str]:
        if v and not EMAIL_RE.match(v):
            raise ValueError("邮箱格式不正确")
        return v

    @field_validator("real_name")
    @classmethod
    def _check_real_name(cls, v: str) -> str:
        v = (v or "").strip()
        if not (REAL_NAME_MIN <= len(v) <= REAL_NAME_MAX):
            raise ValueError(f"姓名需为{REAL_NAME_MIN}-{REAL_NAME_MAX}个字符")
        if PURE_NUMBER_RE.match(v) or PURE_SYMBOL_RE.match(v):
            raise ValueError("姓名不能为纯数字或纯符号")
        return v

    @field_validator("organization_name")
    @classmethod
    def _check_org_name(cls, v: Optional[str]) -> Optional[str]:
        # 空字符串/纯空白视为未填写，等价于 None，避免学生/教师角色误触发长度校验
        if v is not None:
            v = v.strip()
            if not v:
                return None
            if not (ORG_NAME_MIN <= len(v) <= ORG_NAME_MAX):
                raise ValueError(f"单位名称需为{ORG_NAME_MIN}-{ORG_NAME_MAX}个字")
        return v


class UserLogin(BaseModel):
    username: str
    password: str


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_code: str
    username: str
    real_name: str
    role: str
    phone: Optional[str] = None
    email: Optional[str] = None
    status: str
    audit_status: str
    must_change_password: bool = False
    audit_submitted_at: datetime
    audit_round: int
    requested_org_id: Optional[int] = None
    audit_remark: Optional[str] = None
    created_at: datetime


class UserAuditIn(InputRules, BaseModel):
    expected_audit_round: int = Field(..., gt=0)
    result: str = Field(..., description="APPROVED/REJECTED")
    remark: Optional[str] = None


class ProfileUpdateIn(InputRules, BaseModel):
    real_name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None


class AdminUserUpdateIn(InputRules, BaseModel):
    """管理员修改用户信息：姓名/手机号/邮箱/角色/状态（选填，仅更新传入字段）。"""

    real_name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    role: Optional[str] = None
    status: Optional[str] = None

    @field_validator("real_name")
    @classmethod
    def _check_real_name(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        v = v.strip()
        if not (REAL_NAME_MIN <= len(v) <= REAL_NAME_MAX):
            raise ValueError(f"姓名需为{REAL_NAME_MIN}-{REAL_NAME_MAX}个字符")
        if PURE_NUMBER_RE.match(v) or PURE_SYMBOL_RE.match(v):
            raise ValueError("姓名不能为纯数字或纯符号")
        return v

    @field_validator("phone")
    @classmethod
    def _check_phone(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        if not PHONE_RE.match(v):
            raise ValueError("手机号需为11位有效手机号")
        return v

    @field_validator("email")
    @classmethod
    def _check_email(cls, v: Optional[str]) -> Optional[str]:
        if v is None or not v.strip():
            return None
        if not EMAIL_RE.match(v):
            raise ValueError("邮箱格式不正确")
        return v

    @field_validator("role")
    @classmethod
    def _check_role(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        if v not in ALL_ROLES:
            raise ValueError("角色非法")
        return v

    @field_validator("status")
    @classmethod
    def _check_status(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        if v not in (USER_STATUS_NORMAL, USER_STATUS_DISABLED):
            raise ValueError("状态非法")
        return v


class AdminPasswordResetIn(InputRules, BaseModel):
    """管理员重置用户密码。"""

    new_password: str = Field(...)

    @field_validator("new_password")
    @classmethod
    def _check_password(cls, v: str) -> str:
        if not PASSWORD_RE.match(v or ""):
            raise ValueError("密码需至少6位且同时包含字母和数字")
        return v
