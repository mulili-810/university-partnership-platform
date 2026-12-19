"""合作申请接口：提交、列表、详情、处理、站内消息。"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ..core.response import success
from ..core.security import get_current_user
from ..database import get_db
from ..models.user import SysUser
from ..schemas.application import ApplicationCreateIn, ApplicationProcessIn, MessageSendIn
from ..services import application_service

router = APIRouter(tags=["applications"])


@router.post("/api/applications")
def create_application(
    data: ApplicationCreateIn,
    user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    app = application_service.create_application(db, user, data)
    return success(application_service.serialize_application(db, app), "申请提交成功")


@router.get("/api/applications")
def list_applications(
    scope: str = Query("ALL", description="MY/RECEIVED/ALL"),
    status: str | None = None,
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    total, items = application_service.list_applications(db, user, scope, status, page, size)
    return success(
        {
            "total": total,
            "items": [application_service.serialize_application(db, a, with_versions=False) for a in items],
        }
    )


@router.get("/api/applications/{app_id}")
def get_application(
    app_id: int,
    user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    app = application_service.get_application(db, user, app_id)
    return success(application_service.serialize_application(db, app, with_versions=True))


@router.post("/api/applications/{app_id}/process")
def process_application(
    app_id: int,
    data: ApplicationProcessIn,
    user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    app = application_service.process_application(db, user, app_id, data)
    return success(application_service.serialize_application(db, app, with_versions=False), "处理完成")


@router.get("/api/applications/{app_id}/messages")
def list_messages(
    app_id: int,
    before_id: int | None = Query(None, gt=0),
    after_id: int | None = Query(None, gt=0),
    limit: int = Query(50, ge=1, le=100),
    user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if before_id and after_id:
        from fastapi import HTTPException
        raise HTTPException(422, "before_id 与 after_id 不能同时提交")
    msgs = application_service.list_messages(db, user, app_id, before_id, after_id, limit)
    return success({"items": [application_service.serialize_message(db, m) for m in msgs], "has_more":len(msgs)==limit})


@router.post("/api/applications/{app_id}/messages")
def send_message(
    app_id: int,
    data: MessageSendIn,
    user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    msg = application_service.send_message(db, user, app_id, data)
    return success(application_service.serialize_message(db, msg), "发送成功")
