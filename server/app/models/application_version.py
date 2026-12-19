from sqlalchemy import ForeignKey
from app.core.time import utcnow
from datetime import datetime

from sqlalchemy import BigInteger, Boolean, Column, DateTime, Integer, String

from ..database import Base


class ApplicationVersion(Base):
    __tablename__ = "application_version"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    application_id = Column(BigInteger, ForeignKey("cooperation_application.id"), nullable=False)
    version_number = Column(Integer, nullable=False)
    application_content = Column(String(4000), nullable=False)
    is_latest = Column(Boolean, nullable=False, default=False)
    submitted_at = Column(DateTime, nullable=False, default=utcnow)
    processed_at = Column(DateTime, nullable=True)
    processor_id = Column(BigInteger, ForeignKey("sys_user.id"), nullable=True)
    process_result = Column(String(20), nullable=True)
    process_comment = Column(String(1000), nullable=True)
