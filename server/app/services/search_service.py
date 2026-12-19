from .organization_service import approved_org_exists
from ..models.organization_member import OrganizationMember
from ..models.user import SysUser
"""全局检索：跨单位/资源/成果的关键词搜索（检索系统）。"""
from sqlalchemy import or_
from sqlalchemy.orm import Session

from ..core.constants import ACH_STATUS_PUBLISHED, ORG_STATUS_NORMAL, RESOURCE_STATUS_PUBLISHED
from ..models.cooperation_resource import CooperationResource
from ..models.organization import Organization
from ..models.research_achievement import ResearchAchievement


def global_search(db: Session, keyword: str, limit: int = 5):
    kw = (keyword or "").strip()
    if not kw:
        return {"organizations": [], "resources": [], "achievements": []}

    orgs = (
        db.query(Organization)
        .filter(Organization.status == ORG_STATUS_NORMAL, approved_org_exists(), Organization.organization_name.contains(kw))
        .order_by(Organization.id.desc())
        .limit(limit)
        .all()
    )
    resources = (
        db.query(CooperationResource)
        .join(Organization, CooperationResource.organization_id == Organization.id)
        .filter(Organization.status == ORG_STATUS_NORMAL,
            CooperationResource.status == RESOURCE_STATUS_PUBLISHED,
            or_(
                CooperationResource.title.contains(kw),
                CooperationResource.description.contains(kw),
            ),
        )
        .order_by(CooperationResource.id.desc())
        .limit(limit)
        .all()
    )
    achievements = (
        db.query(ResearchAchievement)
        .filter(
            ResearchAchievement.status == ACH_STATUS_PUBLISHED,
            or_(
                ResearchAchievement.title.contains(kw),
                ResearchAchievement.description.contains(kw),
            ),
        )
        .order_by(ResearchAchievement.id.desc())
        .limit(limit)
        .all()
    )

    return {
        "organizations": [{"id": o.id, "name": o.organization_name} for o in orgs],
        "resources": [
            {"id": r.id, "title": r.title, "resource_type": r.resource_type} for r in resources
        ],
        "achievements": [
            {"id": a.id, "title": a.title, "achievement_type": a.achievement_type} for a in achievements
        ],
    }
