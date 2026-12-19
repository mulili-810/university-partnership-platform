from sqlalchemy import ForeignKey
from app.core.time import utcnow
from datetime import datetime

from sqlalchemy import BigInteger, Column, DateTime, String

from ..database import Base


class CooperationResource(Base):
    __tablename__ = "cooperation_resource"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    resource_code = Column(String(32), unique=True, nullable=False)
    organization_id = Column(BigInteger, ForeignKey("organization.id"), nullable=False)
    resource_type = Column(String(20), nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(String(4000), nullable=True)
    requirements = Column(String(2000), nullable=True)
    publish_user_id = Column(BigInteger, ForeignKey("sys_user.id"), nullable=False)
    status = Column(String(20), nullable=False, default="PUBLISHED")
    created_at = Column(DateTime, nullable=False, default=utcnow)
    updated_at = Column(DateTime, nullable=False, default=utcnow, onupdate=utcnow)
