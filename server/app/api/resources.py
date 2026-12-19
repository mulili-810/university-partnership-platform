from ..services.prefetch import prefetch
"""合作资源接口：类型、列表（公开）、详情、发布、修改、删除、本人资源。"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ..core.response import success
from ..core.security import get_current_user
from ..database import get_db
from ..models.user import SysUser
from ..schemas.resource import ResourceCreateIn, ResourceUpdateIn
from ..services import resource_service

router = APIRouter(tags=["resources"])


@router.get("/api/resources/types")
def list_types():
    return success(resource_service.list_resource_types())


@router.get("/api/resources")
def list_resources(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    resource_type: str | None = None,
    keyword: str | None = None,
    user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    total, items = resource_service.list_resources(db, page, size, resource_type, keyword)
    prefetch(db, items)
    return success({"total": total, "items": [resource_service.serialize_resource(db, r) for r in items]})


@router.get("/api/resources/mine")
def list_my_resources(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    total, items = resource_service.list_my_resources(db, user, page, size)
    prefetch(db, items)
    return success({"total": total, "items": [resource_service.serialize_resource(db, r) for r in items]})


@router.post("/api/resources")
def create_resource(
    data: ResourceCreateIn,
    user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    r = resource_service.create_resource(db, user, data)
    return success(resource_service.serialize_resource(db, r), "发布成功")


@router.get("/api/resources/{resource_id}")
def get_resource(
    resource_id: int,
    user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    r = resource_service.get_resource(db, resource_id, user)
    return success(resource_service.serialize_resource(db, r))


@router.put("/api/resources/{resource_id}")
def update_resource(
    resource_id: int,
    data: ResourceUpdateIn,
    user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    r = resource_service.update_resource(db, resource_id, user, data)
    return success(resource_service.serialize_resource(db, r), "保存成功")


@router.delete("/api/resources/{resource_id}")
def delete_resource(
    resource_id: int,
    user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resource_service.delete_resource(db, resource_id, user)
    return success(msg="删除成功")
