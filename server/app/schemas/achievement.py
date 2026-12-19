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


class AuthorOut(BaseModel):
    user_id: int
    real_name: str
    role: str
    author_order: int


class AchievementCreateIn(InputRules, BaseModel):
    title: str = Field(..., max_length=200)
    achievement_type: Optional[str] = None
    description: Optional[str] = Field(default=None, max_length=4000)
    author_ids: Optional[list[int]] = Field(default=None, description="作者用户ID列表，按顺序（第1位为一作）")

    @field_validator("title")
    @classmethod
    def _check_title(cls, v: str) -> str:
        v = _strip(v)
        if not v:
            raise ValueError("标题不能为空")
        return v

    @field_validator("description")
    @classmethod
    def _strip_desc(cls, v: Optional[str]) -> Optional[str]:
        return _strip(v)


class AchievementUpdateIn(InputRules, BaseModel):
    title: Optional[str] = Field(default=None, max_length=200)
    achievement_type: Optional[str] = None
    description: Optional[str] = Field(default=None, max_length=4000)
    status: Optional[str] = None
    author_ids: Optional[list[int]] = None

    @field_validator("title")
    @classmethod
    def _check_title(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        v = _strip(v)
        if not v:
            raise ValueError("标题不能为空")
        return v

    @field_validator("description")
    @classmethod
    def _strip_desc(cls, v: Optional[str]) -> Optional[str]:
        return _strip(v)


class AchievementOut(BaseModel):
    id: int
    achievement_code: str
    title: str
    achievement_type: Optional[str] = None
    description: Optional[str] = None
    publish_user_id: int
    publish_user_name: Optional[str] = None
    status: str
    created_at: datetime
    updated_at: datetime
    authors: list[AuthorOut] = []
