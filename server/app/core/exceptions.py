"""全局异常处理，统一转为 {code, msg, data} 结构。"""
from fastapi import FastAPI, Request
import logging
import traceback
from pathlib import Path
import uuid
from sqlalchemy.exc import IntegrityError
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from .response import fail


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(StarletteHTTPException)
    async def http_exc_handler(request: Request, exc: StarletteHTTPException):
        return JSONResponse(
            status_code=exc.status_code,
            content=fail(exc.status_code, str(exc.detail)),
        )

    @app.exception_handler(RequestValidationError)
    async def validation_handler(request: Request, exc: RequestValidationError):
        # 只提取可序列化的字段，避免 Pydantic 的 input/ctx 里夹带 bytes 导致 JSON 报错
        errors = [
            {
                "loc": [str(x) for x in e.get("loc", [])],
                "msg": str(e.get("msg", "")),
                "type": str(e.get("type", "")),
            }
            for e in exc.errors()
        ]
        return JSONResponse(
            status_code=422,
            content=fail(422, "参数校验失败", errors),
        )

    @app.exception_handler(IntegrityError)
    async def integrity_handler(request: Request, exc: IntegrityError):
        return JSONResponse(status_code=409, content=fail(409, "数据冲突或关联记录发生变化，请刷新后重试"))

    @app.exception_handler(Exception)
    async def generic_handler(request: Request, exc: Exception):
        trace_id = uuid.uuid4().hex
        frames=[f"{Path(f.filename).name}:{f.lineno}:{f.name}" for f in traceback.extract_tb(exc.__traceback__)]
        logging.getLogger(__name__).error("request_failed trace=%s type=%s frames=%s", trace_id, type(exc).__name__, frames)
        return JSONResponse(status_code=500, content=fail(500, "服务器内部错误，请联系管理员", {"trace_id": trace_id}))
