from sqlalchemy import Column, BigInteger, Integer, String, DateTime, Boolean, ForeignKey, UniqueConstraint
from ..database import Base
from ..core.time import utcnow

class AdminNotification(Base):
    __tablename__ = 'admin_notification'
    __table_args__ = (UniqueConstraint('subject_id', 'audit_round', 'admin_id'),)
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    subject_id = Column(BigInteger, ForeignKey('sys_user.id'), nullable=False)
    audit_round = Column(Integer, nullable=False)
    admin_id = Column(BigInteger, ForeignKey('sys_user.id'), nullable=False)
    title = Column(String(200), nullable=False)
    is_read = Column(Boolean, nullable=False, default=False)
    resolved = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime, nullable=False, default=utcnow)
    email_status = Column(String(20), nullable=False, default='PENDING')
    attempts = Column(Integer, nullable=False, default=0)
    next_attempt_at = Column(DateTime, nullable=False, default=utcnow)
    last_error = Column(String(100), nullable=True)

class WorkerState(Base):
    __tablename__ = 'worker_state'
    id = Column(Integer, primary_key=True)
    checked_at = Column(DateTime, nullable=False, default=utcnow)
