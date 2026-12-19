from app.core.time import utcnow
from datetime import datetime

from sqlalchemy import Integer, Boolean, BigInteger, Column, DateTime, String

from ..database import Base


class SysUser(Base):
    __tablename__ = "sys_user"

    token_version = Column(Integer, nullable=False, default=0, server_default='0')
    must_change_password = Column(Boolean, nullable=False, default=False, server_default='0')
    audit_round = Column(Integer, nullable=False, default=1, server_default='1')
    audit_submitted_at = Column(DateTime, nullable=False, default=utcnow)
    requested_org_id = Column(BigInteger, nullable=True)
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_code = Column(String(32), unique=True, nullable=False)
    username = Column(String(64), unique=True, nullable=False)
    password_hash = Column(String(128), nullable=False)
    real_name = Column(String(64), nullable=False)
    role = Column(String(20), nullable=False)
    phone = Column(String(20), nullable=True)
    email = Column(String(128), nullable=True)
    status = Column(String(20), nullable=False, default="NORMAL")
    audit_status = Column(String(20), nullable=False, default="PENDING")
    audit_remark = Column(String(255), nullable=True)
    created_at = Column(DateTime, nullable=False, default=utcnow)
    updated_at = Column(DateTime, nullable=False, default=utcnow, onupdate=utcnow)
