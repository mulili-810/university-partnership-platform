from ..core.input_rules import InputRules
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class OrganizationPublicOut(BaseModel):
    """公开视图：不含受保护联系方式。"""

    model_config = ConfigDict(from_attributes=True)

    id: int
    organization_code: str
    organization_name: str
    organization_type: str
    address: Optional[str] = None
    introduction: Optional[str] = None
    public_phone: Optional[str] = None
    contact_name: Optional[str] = None
    status: str
    created_at: datetime


class OrganizationFullOut(OrganizationPublicOut):
    """完整视图：含受保护联系方式（本单位联络员/管理员可见）。"""

    private_phone: Optional[str] = None
    contact_phone: Optional[str] = None


class OrganizationUpdateIn(InputRules, BaseModel):
    organization_name: Optional[str] = None
    organization_type: Optional[str] = None
    address: Optional[str] = None
    introduction: Optional[str] = None
    public_phone: Optional[str] = None
    private_phone: Optional[str] = None
    contact_name: Optional[str] = None
    contact_phone: Optional[str] = None
