"""健康检查接口。"""
from fastapi import APIRouter
from sqlalchemy import text

from ..core.response import success, fail
from ..database import engine

router = APIRouter(tags=["health"])


@router.get("/api/health")
def health():
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return success({"status": "ok", "database": "connected"}, "服务正常")
    except Exception as e:  # noqa: BLE001
        return fail(500, f"数据库连接失败: {e}", {"status": "error", "database": "disconnected"})
