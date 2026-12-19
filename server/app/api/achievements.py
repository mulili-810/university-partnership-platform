from ..services.prefetch import prefetch
"""科研成果接口：类型、列表（公开）、详情、发布、修改、删除、本人成果。"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ..core.response import success
from ..core.security import get_current_user
from ..database import get_db
from ..models.user import SysUser
from ..schemas.achievement import AchievementCreateIn, AchievementUpdateIn
from ..services import achievement_service

router = APIRouter(tags=["achievements"])


@router.get("/api/achievements/types")
def list_types():
    return success(achievement_service.list_achievement_types())


@router.get("/api/achievements")
def list_achievements(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    achievement_type: str | None = None,
    keyword: str | None = None,
    user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    total, items = achievement_service.list_achievements(db, page, size, achievement_type, keyword)
    prefetch(db, items)
    return success({"total": total, "items": [achievement_service.serialize_achievement(db, a) for a in items]})


@router.get("/api/achievements/mine")
def list_my_achievements(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    total, items = achievement_service.list_my_achievements(db, user, page, size)
    prefetch(db, items)
    return success({"total": total, "items": [achievement_service.serialize_achievement(db, a) for a in items]})


@router.post("/api/achievements")
def create_achievement(
    data: AchievementCreateIn,
    user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    a = achievement_service.create_achievement(db, user, data)
    return success(achievement_service.serialize_achievement(db, a), "发布成功")


@router.get("/api/achievements/{achievement_id}")
def get_achievement(
    achievement_id: int,
    user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    a = achievement_service.get_achievement(db, achievement_id, user)
    return success(achievement_service.serialize_achievement(db, a))


@router.put("/api/achievements/{achievement_id}")
def update_achievement(
    achievement_id: int,
    data: AchievementUpdateIn,
    user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    a = achievement_service.update_achievement(db, achievement_id, user, data)
    return success(achievement_service.serialize_achievement(db, a), "保存成功")


@router.delete("/api/achievements/{achievement_id}")
def delete_achievement(
    achievement_id: int,
    user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    achievement_service.delete_achievement(db, achievement_id, user)
    return success(msg="删除成功")
