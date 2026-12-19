"""操作日志：记录关键业务操作 + 查询。"""
from sqlalchemy.orm import Session

from ..models.operation_log import OperationLog
from ..models.user import SysUser


def add_operation_log(
    db: Session,
    user: SysUser | None,
    operation_type: str,
    operation_desc: str | None = None,
    target_type: str | None = None,
    target_id: int | None = None,
) -> None:
    """向当前会话追加一条操作日志（不提交，随业务事务一起提交/回滚）。

    用于关键业务操作，确保"业务操作 + 操作日志"在同一事务内原子完成，
    避免业务已提交而日志丢失、或日志成功而业务回滚的不一致。
    """
    db.add(
        OperationLog(
            user_id=user.id if user else None,
            operation_type=operation_type,
            operation_desc=operation_desc,
            target_type=target_type,
            target_id=str(target_id) if target_id is not None else None,
        )
    )


def log_operation(
    db: Session,
    user: SysUser | None,
    operation_type: str,
    operation_desc: str | None = None,
    target_type: str | None = None,
    target_id: int | None = None,
) -> None:
    """记录一条操作日志（独立事务，日志失败不影响业务）。

    仅用于无业务提交的辅助操作；关键业务请使用 add_operation_log 与业务同事务。
    """
    try:
        add_operation_log(db, user, operation_type, operation_desc, target_type, target_id)
        db.commit()
    except Exception:
        db.rollback()


def list_logs(db: Session, page: int, size: int, keyword: str | None):
    q = db.query(OperationLog)
    if keyword:
        q = q.filter(
            OperationLog.operation_desc.contains(keyword)
            | OperationLog.operation_type.contains(keyword)
        )
    total = q.count()
    items = q.order_by(OperationLog.id.desc()).offset((page - 1) * size).limit(size).all()
    return total, items


def serialize_log(db: Session, log: OperationLog) -> dict:
    user = db.get(SysUser, log.user_id) if log.user_id else None
    return {
        "id": log.id,
        "user_id": log.user_id,
        "user_name": user.real_name if user else None,
        "operation_type": log.operation_type,
        "operation_desc": log.operation_desc,
        "target_type": log.target_type,
        "target_id": log.target_id,
        "ip_address": log.ip_address,
        "created_at": log.created_at,
    }
