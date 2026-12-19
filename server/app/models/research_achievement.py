from sqlalchemy import ForeignKey
from app.core.time import utcnow
from datetime import datetime

from sqlalchemy import BigInteger, Column, DateTime, String

from ..database import Base


class ResearchAchievement(Base):
    __tablename__ = "research_achievement"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    achievement_code = Column(String(32), unique=True, nullable=False)
    title = Column(String(200), nullable=False)
    achievement_type = Column(String(32), nullable=True)
    description = Column(String(4000), nullable=True)
    publish_user_id = Column(BigInteger, ForeignKey("sys_user.id"), nullable=False)
    status = Column(String(20), nullable=False, default="PUBLISHED")
    created_at = Column(DateTime, nullable=False, default=utcnow)
    updated_at = Column(DateTime, nullable=False, default=utcnow, onupdate=utcnow)
