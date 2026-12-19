"""科研成果业务：发布、修改、查询、详情、多作者管理。"""
from fastapi import HTTPException
from sqlalchemy.orm import Session

from ..core.codegen import gen_achievement_code
from ..core.constants import (
    ACH_STATUS_LABELS,
    ACH_STATUS_PUBLISHED,
    ACH_TYPE_LABELS,
    ALL_ACH_STATUS,
    ALL_ACH_TYPES,
    AUDIT_APPROVED,
    ROLE_ADMIN,
    ROLE_STUDENT,
    ROLE_TEACHER,
    USER_STATUS_NORMAL,
)
from ..models.achievement_author import AchievementAuthor
from ..models.cooperation_application import CooperationApplication
from ..models.research_achievement import ResearchAchievement
from ..models.user import SysUser
from ..schemas.achievement import AchievementCreateIn, AchievementUpdateIn
from .log_service import add_operation_log


def serialize_achievement(db: Session, a: ResearchAchievement) -> dict:
    cache=db.info.get('author_cache',{})
    authors=cache.get(a.id)
    if authors is None:
        authors=db.query(AchievementAuthor).filter(AchievementAuthor.achievement_id==a.id).order_by(AchievementAuthor.author_order).all()
    author_list = []
    for au in authors:
        u = db.get(SysUser, au.user_id)
        author_list.append(
            {
                "user_id": au.user_id,
                "real_name": u.real_name if u else "未知用户",
                "role": u.role if u else "",
                "author_order": au.author_order,
            }
        )
    pub = db.get(SysUser, a.publish_user_id)
    return {
        "id": a.id,
        "achievement_code": a.achievement_code,
        "title": a.title,
        "achievement_type": a.achievement_type,
        "description": a.description,
        "publish_user_id": a.publish_user_id,
        "publish_user_name": pub.real_name if pub else None,
        "status": a.status,
        "created_at": a.created_at,
        "updated_at": a.updated_at,
        "authors": author_list,
    }


def _validate_authors(db: Session, author_ids: list[int]) -> None:
    """作者校验：非空、去重、均为审核通过的教师/学生。"""
    if not author_ids:
        raise HTTPException(status_code=400, detail="作者列表不能为空")
    if len(author_ids) != len(set(author_ids)):
        raise HTTPException(status_code=400, detail="作者列表存在重复")
    users = db.query(SysUser).filter(SysUser.id.in_(author_ids)).all()
    if len(users) != len(author_ids):
        raise HTTPException(status_code=400, detail="存在无效作者")
    for u in users:
        if u.role not in (ROLE_TEACHER, ROLE_STUDENT):
            raise HTTPException(status_code=400, detail=f"作者「{u.real_name}」不是教师或学生")
        if u.audit_status != AUDIT_APPROVED:
            raise HTTPException(status_code=400, detail=f"作者「{u.real_name}」未通过审核")
        if u.status != USER_STATUS_NORMAL:
            raise HTTPException(status_code=400, detail=f"作者「{u.real_name}」账号已被禁用")


def _set_authors(db: Session, achievement_id: int, author_ids: list[int]) -> None:
    db.query(AchievementAuthor).filter(AchievementAuthor.achievement_id == achievement_id).delete()
    db.flush()
    for idx, uid in enumerate(author_ids, start=1):
        db.add(AchievementAuthor(achievement_id=achievement_id, user_id=uid, author_order=idx))


def create_achievement(db: Session, user: SysUser, data: AchievementCreateIn) -> ResearchAchievement:
    if user.role not in (ROLE_TEACHER, ROLE_STUDENT):
        raise HTTPException(status_code=403, detail="仅教师或学生可发布科研成果")
    if data.achievement_type and data.achievement_type not in ALL_ACH_TYPES:
        raise HTTPException(status_code=400, detail="成果类型非法")
    author_ids = list(data.author_ids) if data.author_ids else [user.id]
    if user.id not in author_ids:
        author_ids = [user.id] + author_ids
    _validate_authors(db, author_ids)
    a = ResearchAchievement(
        achievement_code=gen_achievement_code(),
        title=data.title,
        achievement_type=data.achievement_type,
        description=data.description,
        publish_user_id=user.id,
        status=ACH_STATUS_PUBLISHED,
    )
    db.add(a)
    db.flush()
    _set_authors(db, a.id, author_ids)
    add_operation_log(db, user, "PUBLISH_ACHIEVEMENT", f"发布科研成果：{a.title}", "achievement", a.id)
    db.commit()
    db.refresh(a)
    return a


def get_achievement(db: Session, achievement_id: int, user: SysUser) -> ResearchAchievement:
    a = db.get(ResearchAchievement, achievement_id)
    if a is None:
        raise HTTPException(status_code=404, detail="成果不存在")
    # 管理员、发布者本人、成果作者可查看任意状态的成果
    if user.role == ROLE_ADMIN or a.publish_user_id == user.id:
        return a
    is_author = (
        db.query(AchievementAuthor.id)
        .filter(
            AchievementAuthor.achievement_id == a.id,
            AchievementAuthor.user_id == user.id,
        )
        .first()
    )
    if is_author is not None:
        return a
    # 普通用户仅可查看「已发布」的成果，否则视为不存在（不暴露成果存在性）
    if a.status != ACH_STATUS_PUBLISHED:
        raise HTTPException(status_code=404, detail="成果不存在或已隐藏")
    return a


def _check_owner(db: Session, a: ResearchAchievement, user: SysUser) -> None:
    if user.role != ROLE_ADMIN and a.publish_user_id != user.id:
        raise HTTPException(status_code=403, detail="只能操作本人发布的成果")


def update_achievement(db: Session, achievement_id: int, user: SysUser, data: AchievementUpdateIn) -> ResearchAchievement:
    a = db.get(ResearchAchievement, achievement_id)
    if a is None:
        raise HTTPException(status_code=404, detail="成果不存在")
    _check_owner(db, a, user)
    payload = data.model_dump(exclude_unset=True)
    if payload.get("achievement_type") is not None and payload["achievement_type"] not in ALL_ACH_TYPES:
        raise HTTPException(status_code=400, detail="成果类型非法")
    if "status" in payload and payload["status"] not in ALL_ACH_STATUS:
        raise HTTPException(status_code=400, detail="成果状态非法")
    author_ids = payload.pop("author_ids", None)
    for k, v in payload.items():
        setattr(a, k, v)
    if author_ids is not None:
        author_ids = list(author_ids)
        if a.publish_user_id not in author_ids:
            author_ids = [a.publish_user_id] + author_ids
        _validate_authors(db, author_ids)
        _set_authors(db, a.id, author_ids)
    add_operation_log(db, user, "UPDATE_ACHIEVEMENT", f"修改科研成果：{a.title}", "achievement", a.id)
    db.commit()
    db.refresh(a)
    return a


def delete_achievement(db: Session, achievement_id: int, user: SysUser) -> None:
    a = db.get(ResearchAchievement, achievement_id)
    if a is None:
        raise HTTPException(status_code=404, detail="成果不存在")
    _check_owner(db, a, user)
    # 已有申请记录的成果禁止物理删除（避免外键冲突），改为隐藏即可
    has_app = (
        db.query(CooperationApplication.id)
        .filter(CooperationApplication.achievement_id == achievement_id)
        .first()
    )
    if has_app is not None:
        raise HTTPException(status_code=400, detail="该成果已有合作申请，无法删除，请改为隐藏")
    db.query(AchievementAuthor).filter(AchievementAuthor.achievement_id == a.id).delete()
    db.delete(a)
    add_operation_log(db, user, "DELETE_ACHIEVEMENT", f"删除科研成果：{a.title}", "achievement", a.id)
    db.commit()


def list_achievements(db: Session, page: int, size: int, achievement_type: str | None, keyword: str | None):
    q = db.query(ResearchAchievement).filter(ResearchAchievement.status == ACH_STATUS_PUBLISHED)
    if achievement_type:
        q = q.filter(ResearchAchievement.achievement_type == achievement_type)
    if keyword:
        q = q.filter(ResearchAchievement.title.contains(keyword))
    total = q.count()
    items = q.order_by(ResearchAchievement.id.desc()).offset((page - 1) * size).limit(size).all()
    return total, items


def list_my_achievements(db: Session, user: SysUser, page: int, size: int):
    q = db.query(ResearchAchievement).filter(ResearchAchievement.publish_user_id == user.id)
    total = q.count()
    items = q.order_by(ResearchAchievement.id.desc()).offset((page - 1) * size).limit(size).all()
    return total, items


def list_achievement_types():
    return [{"value": k, "label": v} for k, v in ACH_TYPE_LABELS.items()]
