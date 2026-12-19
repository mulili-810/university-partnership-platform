from ..services.prefetch import prefetch
"""管理后台接口：数据统计、全量数据管理、操作日志。"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ..core.constants import ROLE_ADMIN
from ..core.response import success
from ..core.security import require_role
from ..database import get_db
from ..schemas.organization import OrganizationFullOut
from ..services import admin_service, achievement_service, log_service, resource_service

router = APIRouter(tags=["admin"])


# ---------- 统计 ----------

@router.get("/api/admin/stats")
def get_stats(admin=Depends(require_role(ROLE_ADMIN)), db: Session = Depends(get_db)):
    return success(admin_service.get_stats(db))


# ---------- 单位全量管理 ----------

@router.get("/api/admin/organizations")
def list_organizations(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    keyword: str | None = None,
    status: str | None = None,
    admin=Depends(require_role(ROLE_ADMIN)),
    db: Session = Depends(get_db),
):
    total, items = admin_service.list_all_organizations(db, page, size, keyword, status)
    prefetch(db, items)
    return success({"total": total, "items": [OrganizationFullOut.model_validate(o).model_dump(mode="json") for o in items]})


@router.post("/api/admin/organizations/{org_id}/status")
def toggle_organization(
    org_id: int,
    data: dict,
    admin=Depends(require_role(ROLE_ADMIN)),
    db: Session = Depends(get_db),
):
    org = admin_service.toggle_organization(db, org_id, data.get("status"), admin)
    return success(OrganizationFullOut.model_validate(org).model_dump(mode="json"), "已更新")


# ---------- 资源全量管理 ----------

@router.get("/api/admin/resources")
def list_resources(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    keyword: str | None = None,
    status: str | None = None,
    admin=Depends(require_role(ROLE_ADMIN)),
    db: Session = Depends(get_db),
):
    total, items = admin_service.list_all_resources(db, page, size, keyword, status)
    prefetch(db, items)
    return success({"total": total, "items": [resource_service.serialize_resource(db, r) for r in items]})


@router.post("/api/admin/resources/{resource_id}/status")
def set_resource_status(
    resource_id: int,
    data: dict,
    admin=Depends(require_role(ROLE_ADMIN)),
    db: Session = Depends(get_db),
):
    r = admin_service.set_resource_status(db, resource_id, data.get("status"), admin)
    return success(resource_service.serialize_resource(db, r), "已更新")


# ---------- 成果全量管理 ----------

@router.get("/api/admin/achievements")
def list_achievements(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    keyword: str | None = None,
    status: str | None = None,
    admin=Depends(require_role(ROLE_ADMIN)),
    db: Session = Depends(get_db),
):
    total, items = admin_service.list_all_achievements(db, page, size, keyword, status)
    prefetch(db, items)
    return success({"total": total, "items": [achievement_service.serialize_achievement(db, a) for a in items]})


@router.post("/api/admin/achievements/{achievement_id}/status")
def set_achievement_status(
    achievement_id: int,
    data: dict,
    admin=Depends(require_role(ROLE_ADMIN)),
    db: Session = Depends(get_db),
):
    a = admin_service.set_achievement_status(db, achievement_id, data.get("status"), admin)
    return success(achievement_service.serialize_achievement(db, a), "已更新")


# ---------- 操作日志 ----------

@router.get("/api/admin/logs")
def list_logs(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    keyword: str | None = None,
    admin=Depends(require_role(ROLE_ADMIN)),
    db: Session = Depends(get_db),
):
    total, items = log_service.list_logs(db, page, size, keyword)
    prefetch(db, items)
    return success({"total": total, "items": [log_service.serialize_log(db, l) for l in items]})
