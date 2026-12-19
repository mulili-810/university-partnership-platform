from sqlalchemy import ForeignKey
from app.core.time import utcnow
from datetime import datetime

from sqlalchemy import BigInteger, Column, DateTime, String

from ..database import Base


class CooperationApplication(Base):
    __tablename__ = "cooperation_application"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    application_code = Column(String(32), unique=True, nullable=False)
    applicant_id = Column(BigInteger, ForeignKey("sys_user.id"), nullable=False)
    resource_id = Column(BigInteger, ForeignKey("cooperation_resource.id"), nullable=True)
    achievement_id = Column(BigInteger, ForeignKey("research_achievement.id"), nullable=True)
    current_version_id = Column(BigInteger, nullable=True)
    status = Column(String(20), nullable=False, default="PENDING")
    created_at = Column(DateTime, nullable=False, default=utcnow)
    updated_at = Column(DateTime, nullable=False, default=utcnow, onupdate=utcnow)
