from sqlalchemy import ForeignKey
from app.core.time import utcnow
from datetime import datetime

from sqlalchemy import BigInteger, Column, DateTime, String

from ..database import Base


class OperationLog(Base):
    __tablename__ = "operation_log"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey("sys_user.id"), nullable=True)
    operation_type = Column(String(50), nullable=False)
    operation_desc = Column(String(500), nullable=True)
    target_type = Column(String(50), nullable=True)
    target_id = Column(String(64), nullable=True)
    ip_address = Column(String(64), nullable=True)
    created_at = Column(DateTime, nullable=False, default=utcnow)
