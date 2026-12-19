from app.core.time import utcnow
"""合作申请业务：提交(重复提交→新增版本)、处理最新版本、版本管理、站内消息(参与方权限)。"""
from datetime import datetime

from fastapi import HTTPException
from sqlalchemy import false, func, or_
from sqlalchemy.exc import IntegrityError, OperationalError
from functools import wraps
import time
from sqlalchemy.orm import Session

from ..core.codegen import gen_application_code
from ..core.constants import (
    ACH_STATUS_PUBLISHED,
    ALL_APP_STATUS,
    APP_STATUS_ACCEPTED,
    APP_STATUS_PENDING,
    APP_STATUS_REJECTED,
    ORG_STATUS_NORMAL,
    RESOURCE_STATUS_PUBLISHED,
    ROLE_ADMIN,
)
from ..models.application_version import ApplicationVersion
from ..models.cooperation_application import CooperationApplication
from ..models.cooperation_resource import CooperationResource
from ..models.message import Message
from ..models.organization import Organization
from ..models.research_achievement import ResearchAchievement
from ..models.user import SysUser
from ..schemas.application import ApplicationCreateIn, ApplicationProcessIn, MessageSendIn
from .log_service import add_operation_log


# ---------- 辅助 ----------

def _target_publish_user_id(db: Session, app: CooperationApplication) -> int | None:
    """申请目标的发布人（处理人）。"""
    if app.resource_id:
        res = db.get(CooperationResource, app.resource_id)
        return res.publish_user_id if res else None
    if app.achievement_id:
        ach = db.get(ResearchAchievement, app.achievement_id)
        return ach.publish_user_id if ach else None
    return None


def _party_ids(db: Session, app: CooperationApplication) -> set[int]:
    """参与方集合：申请人 + 处理人（发布方）。"""
    parties = {app.applicant_id}
    p = _target_publish_user_id(db, app)
    if p is not None:
        parties.add(p)
    return parties


def _is_party(db: Session, app: CooperationApplication, user: SysUser) -> bool:
    return user.role == ROLE_ADMIN or user.id in _party_ids(db, app)


def _target_info(db: Session, app: CooperationApplication) -> tuple[str | None, str | None]:
    """返回 (target_type, target_title)。"""
    if app.resource_id:
        res = db.get(CooperationResource, app.resource_id)
        if res:
            return "resource", res.title
    if app.achievement_id:
        ach = db.get(ResearchAchievement, app.achievement_id)
        if ach:
            return "achievement", ach.title
    return None, None


def _serialize_version(db: Session, v: ApplicationVersion) -> dict:
    proc_name = None
    if v.processor_id:
        u = db.get(SysUser, v.processor_id)
        proc_name = u.real_name if u else None
    return {
        "id": v.id,
        "version_number": v.version_number,
        "application_content": v.application_content,
        "is_latest": bool(v.is_latest),
        "submitted_at": v.submitted_at,
        "processed_at": v.processed_at,
        "processor_id": v.processor_id,
        "processor_name": proc_name,
        "process_result": v.process_result,
        "process_comment": v.process_comment,
    }


def serialize_application(db: Session, app: CooperationApplication, with_versions: bool = True) -> dict:
    applicant = db.get(SysUser, app.applicant_id)
    processor_id = _target_publish_user_id(db, app)
    processor = db.get(SysUser, processor_id) if processor_id else None
    target_type, target_title = _target_info(db, app)
    versions = []
    if with_versions:
        vs = (
            db.query(ApplicationVersion)
            .filter(ApplicationVersion.application_id == app.id)
            .order_by(ApplicationVersion.version_number.desc())
            .all()
        )
        versions = [_serialize_version(db, v) for v in vs]
    return {
        "id": app.id,
        "application_code": app.application_code,
        "applicant_id": app.applicant_id,
        "applicant_name": applicant.real_name if applicant else None,
        "resource_id": app.resource_id,
        "achievement_id": app.achievement_id,
        "target_type": target_type,
        "target_title": target_title,
        "processor_id": processor_id,
        "processor_name": processor.real_name if processor else None,
        "status": app.status,
        "current_version_id": app.current_version_id,
        "created_at": app.created_at,
        "updated_at": app.updated_at,
        "versions": versions,
    }


# ---------- 提交申请 ----------

def _find_main_record(db: Session, user: SysUser, data: ApplicationCreateIn) -> CooperationApplication | None:
    """按申请人 + 目标（资源/成果）查询申请主记录（一人一目标一主记录）。"""
    q = db.query(CooperationApplication).filter(CooperationApplication.applicant_id == user.id)
    if data.resource_id is not None:
        q = q.filter(CooperationApplication.resource_id == data.resource_id)
    else:
        q = q.filter(CooperationApplication.achievement_id == data.achievement_id)
    return q.populate_existing().with_for_update().first()


def _append_version(db: Session, app: CooperationApplication, data: ApplicationCreateIn) -> CooperationApplication:
    """在已有主记录上新增一个版本（不提交，由调用方统一提交）。

    并发保护：版本号分配、旧版本失效、新版本创建、主表更新均在同一个
    Session 事务内完成；若两个并发请求分配到相同版本号，后提交者触发
    唯一约束 (application_id, version_number) 冲突，此处回滚并有限次重试，
    最终只保留一个最新版本。
    """
    previous = db.query(ApplicationVersion).filter(ApplicationVersion.application_id==app.id).order_by(ApplicationVersion.version_number.desc()).with_for_update().first()
    max_ver = previous.version_number if previous else 0
    db.query(ApplicationVersion).filter(ApplicationVersion.application_id==app.id,
        ApplicationVersion.is_latest==True).update({ApplicationVersion.is_latest:False})
    v=ApplicationVersion(application_id=app.id,version_number=max_ver+1,
        application_content=data.application_content,is_latest=True)
    db.add(v); db.flush()
    app.current_version_id=v.id; app.status=APP_STATUS_PENDING
    return app


def transaction_retry(fn):
    @wraps(fn)
    def wrapped(db, user, *args, **kwargs):
        uid=user.id
        for attempt in range(3):
            try:
                return fn(db, user, *args, **kwargs)
            except OperationalError as exc:
                db.rollback()
                if getattr(exc.orig,'args',[None])[0] not in (1205,1213) or attempt==2:
                    raise HTTPException(409,'并发冲突，请稍后重试') from None
                time.sleep(0.03*(attempt+1)); user=db.get(SysUser,uid)
    return wrapped

@transaction_retry
def create_application(db: Session, user: SysUser, data: ApplicationCreateIn) -> CooperationApplication:
    if (data.resource_id is None) == (data.achievement_id is None):
        raise HTTPException(status_code=400, detail="申请对象必须在资源与成果中二选一")

    if data.resource_id is not None:
        if user.role not in ("TEACHER","STUDENT"):
            raise HTTPException(403,"合作资源仅限师生申请")
        target = db.get(CooperationResource, data.resource_id)
        if target is None:
            raise HTTPException(status_code=404, detail="资源不存在")
        if target.status != RESOURCE_STATUS_PUBLISHED:
            raise HTTPException(status_code=400, detail="该资源当前不可申请")
        if target.publish_user_id == user.id:
            raise HTTPException(status_code=400, detail="不能向自己发布的资源申请")
        # 单位禁用后，其名下资源不允许再提交新申请（已有申请与历史保留）
        org = db.get(Organization, target.organization_id)
        if org is None or org.status != ORG_STATUS_NORMAL:
            raise HTTPException(status_code=400, detail="该资源所属单位已禁用，暂不可申请")
    else:
        if user.role != "LIAISON":
            raise HTTPException(403,"科研成果仅限合作单位联络员申请")
        target = db.get(ResearchAchievement, data.achievement_id)
        if target is None:
            raise HTTPException(status_code=404, detail="成果不存在")
        if target.status != ACH_STATUS_PUBLISHED:
            raise HTTPException(status_code=400, detail="该成果当前不可申请")
        if target.publish_user_id == user.id:
            raise HTTPException(status_code=400, detail="不能向自己发布的成果申请")

    app = _find_main_record(db, user, data)
    if app is not None:
        app = _append_version(db, app, data)
    else:
        try:
            # 新建主记录 + 版本 1
            app = CooperationApplication(
                application_code=gen_application_code(),
                applicant_id=user.id,
                resource_id=data.resource_id,
                achievement_id=data.achievement_id,
                status=APP_STATUS_PENDING,
            )
            db.add(app)
            db.flush()
            version = ApplicationVersion(
                application_id=app.id,
                version_number=1,
                application_content=data.application_content,
                is_latest=True,
            )
            db.add(version)
            db.flush()
            app.current_version_id = version.id
        except IntegrityError:
            # 并发重复提交：唯一约束冲突，说明主记录已被其他请求抢先创建，回滚后改走"新增版本"。
            db.rollback()
            app = _find_main_record(db, user, data)
            if app is None:
                raise HTTPException(status_code=409, detail="申请提交冲突，请稍后重试")
            app = _append_version(db, app, data)

    add_operation_log(db, user, "SUBMIT_APPLICATION", "提交合作申请", "application", app.id)
    db.commit()
    db.refresh(app)
    return app


# ---------- 处理申请 ----------

@transaction_retry
def process_application(
    db: Session, user: SysUser, app_id: int, data: ApplicationProcessIn
) -> CooperationApplication:
    app = db.query(CooperationApplication).filter(CooperationApplication.id == app_id).populate_existing().with_for_update().first()
    if app is None:
        raise HTTPException(status_code=404, detail="申请不存在")
    if data.result not in (APP_STATUS_ACCEPTED, APP_STATUS_REJECTED):
        raise HTTPException(status_code=400, detail="处理结果非法")
    processor_id = _target_publish_user_id(db, app)
    if user.role != ROLE_ADMIN and user.id != processor_id:
        raise HTTPException(status_code=403, detail="只有发布方或管理员可处理该申请")

    if app.current_version_id != data.expected_version_id:
        raise HTTPException(status_code=409, detail="申请版本已更新，请刷新后重新处理")
    version_id = app.current_version_id
    if version_id is None:
        latest = (
            db.query(ApplicationVersion)
            .filter(ApplicationVersion.application_id == app.id, ApplicationVersion.is_latest == True)  # noqa: E712
            .first()
        )
        if latest is None:
            raise HTTPException(status_code=400, detail="申请无可用版本")
        version_id = latest.id

    # 原子更新：仅当 process_result 仍为 NULL 时才写入，防止两个处理请求并发重复处理。
    # 影响 1 行 = 处理成功；影响 0 行 = 已被其他请求抢先处理。
    updated = (
        db.query(ApplicationVersion)
        .filter(
            ApplicationVersion.id == version_id,
            ApplicationVersion.is_latest == True,
            ApplicationVersion.process_result.is_(None),
        )
        .update(
            {
                ApplicationVersion.process_result: data.result,
                ApplicationVersion.process_comment: data.comment,
                ApplicationVersion.processed_at: utcnow(),
                ApplicationVersion.processor_id: user.id,
            },
            synchronize_session=False,
        )
    )
    if updated == 0:
        db.rollback()
        raise HTTPException(status_code=400, detail="该版本已处理，请等待申请人重新提交")

    app.status = data.result
    add_operation_log(db, user, "PROCESS_APPLICATION", f"处理申请（{data.result}）", "application", app.id)
    db.commit()
    db.refresh(app)
    return app


# ---------- 查询 ----------

def get_application(db: Session, user: SysUser, app_id: int) -> CooperationApplication:
    app = db.query(CooperationApplication).filter(CooperationApplication.id == app_id).first()
    if app is None:
        raise HTTPException(status_code=404, detail="申请不存在")
    if not _is_party(db, app, user):
        raise HTTPException(status_code=403, detail="无权查看该申请")
    return app


def list_applications(db: Session, user: SysUser, scope: str, status: str | None, page: int, size: int):
    """scope: MY=我申请的, RECEIVED=我收到的(待我处理), ALL=我参与的；admin 的 ALL 返回全部。"""
    q = db.query(CooperationApplication)
    if user.role != ROLE_ADMIN:
        my_processor = user.id
        if scope == "MY":
            q = q.filter(CooperationApplication.applicant_id == user.id)
        elif scope == "RECEIVED":
            # 我作为发布方收到的申请：仅包含我发布资源/成果上的申请，不含我自己提交的申请
            my_res = db.query(CooperationResource.id).filter(CooperationResource.publish_user_id == user.id)
            my_ach = db.query(ResearchAchievement.id).filter(ResearchAchievement.publish_user_id == user.id)
            conds = []
            if my_res is not None:
                conds.append(CooperationApplication.resource_id.in_(my_res))
            if my_ach is not None:
                conds.append(CooperationApplication.achievement_id.in_(my_ach))
            q = q.filter(or_(*conds) if conds else false())
        else:  # ALL：我参与的（我提交的 + 我发布资源/成果上收到的）
            my_res = db.query(CooperationResource.id).filter(CooperationResource.publish_user_id == user.id)
            my_ach = db.query(ResearchAchievement.id).filter(ResearchAchievement.publish_user_id == user.id)
            cond = CooperationApplication.applicant_id == user.id
            if my_res is not None:
                cond = cond | CooperationApplication.resource_id.in_(my_res)
            if my_ach is not None:
                cond = cond | CooperationApplication.achievement_id.in_(my_ach)
            q = q.filter(cond)
    if status:
        q = q.filter(CooperationApplication.status == status)
    total = q.count()
    items = q.order_by(CooperationApplication.id.desc()).offset((page - 1) * size).limit(size).all()
    return total, items


# ---------- 站内消息 ----------

def _get_app_or_404(db: Session, app_id: int) -> CooperationApplication:
    app = db.query(CooperationApplication).filter(CooperationApplication.id == app_id).first()
    if app is None:
        raise HTTPException(status_code=404, detail="申请不存在")
    return app


def send_message(db: Session, user: SysUser, app_id: int, data: MessageSendIn) -> Message:
    app = _get_app_or_404(db, app_id)
    if not _is_party(db, app, user):
        raise HTTPException(status_code=403, detail="您不是该申请的参与方，无法发送消息")
    if data.receiver_id not in _party_ids(db, app):
        raise HTTPException(status_code=400, detail="接收人不是该申请的参与方")
    if data.receiver_id == user.id:
        raise HTTPException(status_code=400, detail="不能给自己发送消息")
    msg = Message(
        application_id=app_id,
        sender_id=user.id,
        receiver_id=data.receiver_id,
        content=data.content,
    )
    db.add(msg)
    db.flush()
    add_operation_log(db, user, "SEND_MESSAGE", "发送站内消息", "message", msg.id)
    db.commit()
    db.refresh(msg)
    return msg


def list_messages(db: Session, user: SysUser, app_id: int, before_id=None, after_id=None, limit=50):
    app = _get_app_or_404(db, app_id)
    if not _is_party(db, app, user):
        raise HTTPException(status_code=403, detail="无权查看该申请的消息")
    q = db.query(Message).filter(Message.application_id == app_id)
    if before_id: q=q.filter(Message.id<before_id)
    if after_id: q=q.filter(Message.id>after_id)
    msgs=q.order_by(Message.id.asc() if after_id else Message.id.desc()).limit(limit).all()
    msgs=sorted(msgs,key=lambda m:m.id)
    # 标记接收人为当前用户的消息已读
    changed = False
    for m in msgs:
        if m.receiver_id == user.id and not m.is_read:
            m.is_read = True
            changed = True
    if changed:
        db.commit()
    return msgs


def serialize_message(db: Session, m: Message) -> dict:
    sender = db.get(SysUser, m.sender_id)
    receiver = db.get(SysUser, m.receiver_id)
    return {
        "id": m.id,
        "application_id": m.application_id,
        "sender_id": m.sender_id,
        "sender_name": sender.real_name if sender else None,
        "receiver_id": m.receiver_id,
        "receiver_name": receiver.real_name if receiver else None,
        "content": m.content,
        "is_read": bool(m.is_read),
        "created_at": m.created_at,
    }
