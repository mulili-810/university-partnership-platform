from sqlalchemy import ForeignKey
from app.core.time import utcnow
from datetime import datetime

from sqlalchemy import BigInteger, Column, DateTime, Integer

from ..database import Base


class AchievementAuthor(Base):
    __tablename__ = "achievement_author"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    achievement_id = Column(BigInteger, ForeignKey("research_achievement.id"), nullable=False)
    user_id = Column(BigInteger, ForeignKey("sys_user.id"), nullable=False)
    author_order = Column(Integer, nullable=False)
    created_at = Column(DateTime, nullable=False, default=utcnow)
