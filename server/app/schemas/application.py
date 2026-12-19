from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, field_validator


def _strip(v: Optional[str]) -> Optional[str]:
    if v is None:
        return None
    v = v.strip()
    return v or None


class ApplicationCreateIn(BaseModel):
    resource_id: Optional[int] = None
    achievement_id: Optional[int] = None
    application_content: str = Field(..., max_length=4000)

    @field_validator("application_content")
    @classmethod
    def _check_content(cls, v: str) -> str:
        v = _strip(v)
        if not v:
            raise ValueError("申请内容不能为空")
        return v


class ApplicationProcessIn(BaseModel):
    expected_version_id: int = Field(..., gt=0)
    result: str = Field(..., description="ACCEPTED/REJECTED")
    comment: Optional[str] = Field(default=None, max_length=1000)

    @field_validator("comment")
    @classmethod
    def _strip_comment(cls, v: Optional[str]) -> Optional[str]:
        return _strip(v)


class MessageSendIn(BaseModel):
    content: str = Field(..., max_length=2000)
    receiver_id: int

    @field_validator("content")
    @classmethod
    def _check_content(cls, v: str) -> str:
        v = _strip(v)
        if not v:
            raise ValueError("消息内容不能为空")
        return v


class VersionOut(BaseModel):
    id: int
    version_number: int
    application_content: str
    is_latest: bool
    submitted_at: datetime
    processed_at: Optional[datetime] = None
    processor_id: Optional[int] = None
    processor_name: Optional[str] = None
    process_result: Optional[str] = None
    process_comment: Optional[str] = None


class ApplicationOut(BaseModel):
    id: int
    application_code: str
    applicant_id: int
    applicant_name: Optional[str] = None
    resource_id: Optional[int] = None
    achievement_id: Optional[int] = None
    target_type: Optional[str] = None
    target_title: Optional[str] = None
    processor_id: Optional[int] = None
    processor_name: Optional[str] = None
    status: str
    current_version_id: Optional[int] = None
    created_at: datetime
    updated_at: datetime
    versions: list[VersionOut] = []


class MessageOut(BaseModel):
    id: int
    application_id: int
    sender_id: int
    sender_name: Optional[str] = None
    receiver_id: int
    receiver_name: Optional[str] = None
    content: str
    is_read: bool
    created_at: datetime
