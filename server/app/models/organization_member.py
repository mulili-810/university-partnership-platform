from sqlalchemy import ForeignKey
from app.core.time import utcnow
from datetime import datetime

from sqlalchemy import BigInteger, Column, DateTime, String

from ..database import Base


class OrganizationMember(Base):
    __tablename__ = "organization_member"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    organization_id = Column(BigInteger, ForeignKey("organization.id"), nullable=False)
    user_id = Column(BigInteger, ForeignKey("sys_user.id"), nullable=False)
    member_role = Column(String(20), nullable=False, default="LIAISON")
    created_at = Column(DateTime, nullable=False, default=utcnow)
