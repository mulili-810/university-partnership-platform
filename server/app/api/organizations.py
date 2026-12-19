"""合作单位接口：分类、列表（脱敏）、详情、维护。"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ..core.response import success
from ..core.security import get_current_user
from ..database import get_db
from ..models.user import SysUser
from ..schemas.organization import OrganizationFullOut, OrganizationPublicOut, OrganizationUpdateIn
from ..services import organization_service

router = APIRouter(tags=["organizations"])


@router.get("/api/organizations/types")
def list_types():
    return success(organization_service.list_types())


@router.get("/api/organizations")
def list_organizations(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    org_type: str | None = None,
    keyword: str | None = None,
    user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    total, items = organization_service.list_organizations(db, page, size, org_type, keyword)
    return success(
        {
            "total": total,
            "items": [OrganizationPublicOut.model_validate(o).model_dump(mode="json") for o in items],
        }
    )


@router.get("/api/organizations/{org_id}")
def get_organization(
    org_id: int,
    user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    org, full = organization_service.get_organization(db, org_id, user)
    schema = OrganizationFullOut if full else OrganizationPublicOut
    return success(schema.model_validate(org).model_dump(mode="json"))


@router.put("/api/organizations/{org_id}")
def update_organization(
    org_id: int,
    data: OrganizationUpdateIn,
    user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    org = organization_service.update_organization(db, org_id, user, data)
    return success(OrganizationFullOut.model_validate(org).model_dump(mode="json"), "保存成功")
