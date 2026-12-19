from app.core.time import utcnow
from datetime import datetime

from sqlalchemy import BigInteger, Column, DateTime, String

from ..database import Base


class Organization(Base):
    __tablename__ = "organization"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    organization_code = Column(String(32), unique=True, nullable=False)
    organization_name = Column(String(128), nullable=False)
    organization_type = Column(String(32), nullable=False)
    address = Column(String(255), nullable=True)
    introduction = Column(String(2000), nullable=True)
    public_phone = Column(String(32), nullable=True)
    private_phone = Column(String(32), nullable=True)
    contact_name = Column(String(64), nullable=True)
    contact_phone = Column(String(32), nullable=True)
    status = Column(String(20), nullable=False, default="NORMAL")
    created_at = Column(DateTime, nullable=False, default=utcnow)
    updated_at = Column(DateTime, nullable=False, default=utcnow, onupdate=utcnow)
