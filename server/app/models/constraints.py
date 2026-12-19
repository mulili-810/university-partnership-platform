"""Shared metadata used by schema generation, Alembic, and integration tests."""
from sqlalchemy import UniqueConstraint, CheckConstraint, Index, Column, BigInteger, Computed
from . import *
from .notification import AdminNotification

def unique(model, *cols): model.__table__.append_constraint(UniqueConstraint(*cols))
def check(model, text): model.__table__.append_constraint(CheckConstraint(text))
unique(Organization, 'organization_name')
unique(OrganizationMember, 'organization_id', 'user_id')
unique(OrganizationMember, 'user_id')
unique(AchievementAuthor, 'achievement_id', 'user_id')
unique(AchievementAuthor, 'achievement_id', 'author_order')
unique(CooperationApplication, 'applicant_id', 'resource_id')
unique(CooperationApplication, 'applicant_id', 'achievement_id')
unique(ApplicationVersion, 'application_id', 'version_number')
ApplicationVersion.__table__.append_column(Column('latest_application_id', BigInteger,
    Computed('CASE WHEN is_latest = 1 THEN application_id ELSE NULL END', persisted=True), unique=True))
check(CooperationApplication, '(resource_id IS NOT NULL AND achievement_id IS NULL) OR (resource_id IS NULL AND achievement_id IS NOT NULL)')
check(CooperationApplication, "status IN ('PENDING','ACCEPTED','REJECTED')")
check(ApplicationVersion, 'version_number >= 1')
check(ApplicationVersion, "process_result IS NULL OR process_result IN ('ACCEPTED','REJECTED')")
check(AchievementAuthor, 'author_order >= 1')
check(SysUser, "role IN ('ADMIN','LIAISON','TEACHER','STUDENT')")
check(SysUser, "status IN ('NORMAL','DISABLED')")
check(SysUser, "audit_status IN ('PENDING','APPROVED','REJECTED')")
check(Organization, "organization_type IN ('GOVERNMENT','INSTITUTION','ENTERPRISE','OTHER')")
check(Organization, "status IN ('NORMAL','DISABLED')")
check(CooperationResource, "resource_type IN ('COOP_PROJECT','INTERNSHIP','RECRUITMENT')")
check(CooperationResource, "status IN ('PUBLISHED','PAUSED','ENDED')")
check(ResearchAchievement, "status IN ('PUBLISHED','HIDDEN')")
Index('ix_audit_due', SysUser.audit_status, SysUser.audit_submitted_at)
Index('ix_resource_public', CooperationResource.status, CooperationResource.organization_id)
Index('ix_achievement_public', ResearchAchievement.status)
Index('ix_message_application', Message.application_id, Message.id)
Index('ix_notification_recipient', AdminNotification.admin_id, AdminNotification.is_read)

from sqlalchemy import DateTime
from sqlalchemy.dialects.mysql import DATETIME
from ..database import Base
for table in Base.metadata.tables.values():
    for column in table.columns:
        if isinstance(column.type,DateTime): column.type=column.type.with_variant(DATETIME(fsp=6),'mysql')
