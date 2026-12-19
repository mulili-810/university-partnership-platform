"""管理后台业务：数据统计 + 全量数据管理。"""
from fastapi import HTTPException
from sqlalchemy.orm import Session

from ..core.constants import (
    ALL_ACH_STATUS,
    ALL_ACH_TYPES,
    ALL_APP_STATUS,
    ALL_ORG_TYPES,
    ALL_RESOURCE_STATUS,
    ALL_RESOURCE_TYPES,
    ALL_ROLES,
    APP_STATUS_PENDING,
    AUDIT_PENDING,
    ORG_STATUS_NORMAL,
)
from ..models.cooperation_application import CooperationApplication
from ..models.cooperation_resource import CooperationResource
from ..models.organization import Organization
from ..models.research_achievement import ResearchAchievement
from ..models.user import SysUser
from .log_service import add_operation_log


# ---------- 数据统计 ----------

def get_stats(db: Session) -> dict:
    total_users = db.query(SysUser).count()
    pending_users = db.query(SysUser).filter(SysUser.audit_status == AUDIT_PENDING).count()
    users_by_role = {role: db.query(SysUser).filter(SysUser.role == role).count() for role in ALL_ROLES}

    total_orgs = db.query(Organization).count()
    normal_orgs = db.query(Organization).filter(Organization.status == ORG_STATUS_NORMAL).count()
    orgs_by_type = {
        t: db.query(Organization).filter(Organization.organization_type == t).count() for t in ALL_ORG_TYPES
    }

    total_resources = db.query(CooperationResource).count()
    resources_by_type = {
        t: db.query(CooperationResource).filter(CooperationResource.resource_type == t).count()
        for t in ALL_RESOURCE_TYPES
    }
    resources_by_status = {
        s: db.query(CooperationResource).filter(CooperationResource.status == s).count()
        for s in ALL_RESOURCE_STATUS
    }

    total_achievements = db.query(ResearchAchievement).count()
    achievements_by_type = {
        t: db.query(ResearchAchievement).filter(ResearchAchievement.achievement_type == t).count()
        for t in ALL_ACH_TYPES
    }

    total_applications = db.query(CooperationApplication).count()
    applications_by_status = {
        s: db.query(CooperationApplication).filter(CooperationApplication.status == s).count()
        for s in ALL_APP_STATUS
    }
    pending_applications = applications_by_status.get(APP_STATUS_PENDING, 0)

    return {
        "users": {
            "total": total_users,
            "pending": pending_users,
            "by_role": users_by_role,
        },
        "organizations": {
            "total": total_orgs,
            "normal": normal_orgs,
            "by_type": orgs_by_type,
        },
        "resources": {
            "total": total_resources,
            "by_type": resources_by_type,
            "by_status": resources_by_status,
        },
        "achievements": {
            "total": total_achievements,
            "by_type": achievements_by_type,
        },
        "applications": {
            "total": total_applications,
            "pending": pending_applications,
            "by_status": applications_by_status,
        },
    }


# ---------- 单位全量管理 ----------

def list_all_organizations(db: Session, page: int, size: int, keyword: str | None, status: str | None):
    q = db.query(Organization)
    if keyword:
        q = q.filter(Organization.organization_name.contains(keyword))
    if status:
        q = q.filter(Organization.status == status)
    total = q.count()
    items = q.order_by(Organization.id.desc()).offset((page - 1) * size).limit(size).all()
    return total, items


def toggle_organization(db: Session, org_id: int, status: str, admin: SysUser | None = None) -> Organization:
    if status not in (ORG_STATUS_NORMAL, "DISABLED"):
        raise HTTPException(status_code=400, detail="状态非法")
    org = db.get(Organization, org_id)
    if org is None:
        raise HTTPException(status_code=404, detail="单位不存在")
    org.status = status
    add_operation_log(db, admin, "TOGGLE_ORG", f"将单位「{org.organization_name}」状态改为 {status}", "organization", org.id)
    db.commit()
    db.refresh(org)
    return org


# ---------- 资源全量管理 ----------

def list_all_resources(db: Session, page: int, size: int, keyword: str | None, status: str | None):
    q = db.query(CooperationResource)
    if keyword:
        q = q.filter(CooperationResource.title.contains(keyword))
    if status:
        q = q.filter(CooperationResource.status == status)
    total = q.count()
    items = q.order_by(CooperationResource.id.desc()).offset((page - 1) * size).limit(size).all()
    return total, items


def set_resource_status(db: Session, resource_id: int, status: str, admin: SysUser | None = None) -> CooperationResource:
    if status not in ALL_RESOURCE_STATUS:
        raise HTTPException(status_code=400, detail="状态非法")
    r = db.get(CooperationResource, resource_id)
    if r is None:
        raise HTTPException(status_code=404, detail="资源不存在")
    r.status = status
    add_operation_log(db, admin, "SET_RESOURCE_STATUS", f"将资源「{r.title}」状态改为 {status}", "resource", r.id)
    db.commit()
    db.refresh(r)
    return r


# ---------- 成果全量管理 ----------

def list_all_achievements(db: Session, page: int, size: int, keyword: str | None, status: str | None):
    q = db.query(ResearchAchievement)
    if keyword:
        q = q.filter(ResearchAchievement.title.contains(keyword))
    if status:
        q = q.filter(ResearchAchievement.status == status)
    total = q.count()
    items = q.order_by(ResearchAchievement.id.desc()).offset((page - 1) * size).limit(size).all()
    return total, items


def set_achievement_status(db: Session, achievement_id: int, status: str, admin: SysUser | None = None) -> ResearchAchievement:
    if status not in ALL_ACH_STATUS:
        raise HTTPException(status_code=400, detail="状态非法")
    a = db.get(ResearchAchievement, achievement_id)
    if a is None:
        raise HTTPException(status_code=404, detail="成果不存在")
    a.status = status
    add_operation_log(db, admin, "SET_ACH_STATUS", f"将成果「{a.title}」状态改为 {status}", "achievement", a.id)
    db.commit()
    db.refresh(a)
    return a
