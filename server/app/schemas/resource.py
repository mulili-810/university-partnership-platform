from ..core.input_rules import InputRules
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, field_validator


def _strip(v: Optional[str]) -> Optional[str]:
    """去除首尾空格；纯空白返回 None（视为未填写）。"""
    if v is None:
        return None
    v = v.strip()
    return v or None


class ResourceCreateIn(InputRules, BaseModel):
    resource_type: str = Field(..., description="COOP_PROJECT/INTERNSHIP/RECRUITMENT")
    title: str = Field(..., max_length=200)
    description: Optional[str] = Field(default=None, max_length=4000)
    requirements: Optional[str] = Field(default=None, max_length=2000)

    @field_validator("title")
    @classmethod
    def _check_title(cls, v: str) -> str:
        v = _strip(v)
        if not v:
            raise ValueError("标题不能为空")
        return v

    @field_validator("description", "requirements")
    @classmethod
    def _strip_optional(cls, v: Optional[str]) -> Optional[str]:
        return _strip(v)


class ResourceUpdateIn(InputRules, BaseModel):
    resource_type: Optional[str] = None
    title: Optional[str] = Field(default=None, max_length=200)
    description: Optional[str] = Field(default=None, max_length=4000)
    requirements: Optional[str] = Field(default=None, max_length=2000)
    status: Optional[str] = None

    @field_validator("title")
    @classmethod
    def _check_title(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        v = _strip(v)
        if not v:
            raise ValueError("标题不能为空")
        return v

    @field_validator("description", "requirements")
    @classmethod
    def _strip_optional(cls, v: Optional[str]) -> Optional[str]:
        return _strip(v)


class ResourceOut(BaseModel):
    id: int
    resource_code: str
    organization_id: int
    organization_name: Optional[str] = None
    resource_type: str
    title: str
    description: Optional[str] = None
    requirements: Optional[str] = None
    publish_user_id: int
    publish_user_name: Optional[str] = None
    status: str
    created_at: datetime
    updated_at: datetime
