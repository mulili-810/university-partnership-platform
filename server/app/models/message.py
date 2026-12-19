from sqlalchemy import ForeignKey
from app.core.time import utcnow
from datetime import datetime

from sqlalchemy import BigInteger, Boolean, Column, DateTime, String

from ..database import Base


class Message(Base):
    __tablename__ = "message"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    application_id = Column(BigInteger, ForeignKey("cooperation_application.id"), nullable=False)
    sender_id = Column(BigInteger, ForeignKey("sys_user.id"), nullable=False)
    receiver_id = Column(BigInteger, ForeignKey("sys_user.id"), nullable=False)
    content = Column(String(2000), nullable=False)
    is_read = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime, nullable=False, default=utcnow)
