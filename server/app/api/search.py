"""全局检索接口。"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ..core.response import success
from ..core.security import get_current_user
from ..database import get_db
from ..models.user import SysUser
from ..services import search_service

router = APIRouter(tags=["search"])


@router.get("/api/search")
def search(
    keyword: str = Query("", max_length=50),
    user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return success(search_service.global_search(db, keyword))
