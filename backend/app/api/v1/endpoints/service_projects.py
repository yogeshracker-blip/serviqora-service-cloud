import uuid

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.service_project import (
    RequestTypeCreate,
    RequestTypeResponse,
    ServiceProjectCreate,
    ServiceProjectResponse,
)
from app.services import project_service

router = APIRouter(prefix="/service-projects", tags=["Service Projects"])


@router.get("", response_model=list[ServiceProjectResponse])
async def list_service_projects(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[ServiceProjectResponse]:
    return [
        ServiceProjectResponse.model_validate(item)
        for item in await project_service.list_projects(db, current_user)
    ]


@router.post("", response_model=ServiceProjectResponse, status_code=status.HTTP_201_CREATED)
async def create_service_project(
    payload: ServiceProjectCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ServiceProjectResponse:
    return ServiceProjectResponse.model_validate(
        await project_service.create_project(db, current_user, payload)
    )


@router.get("/{project_id}", response_model=ServiceProjectResponse)
async def get_service_project(
    project_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ServiceProjectResponse:
    return ServiceProjectResponse.model_validate(
        await project_service.get_project(db, current_user, project_id)
    )


@router.get("/{project_id}/request-types", response_model=list[RequestTypeResponse])
async def list_request_types(
    project_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[RequestTypeResponse]:
    return [
        RequestTypeResponse.model_validate(item)
        for item in await project_service.list_request_types(
            db,
            current_user,
            project_id,
        )
    ]


@router.post(
    "/{project_id}/request-types",
    response_model=RequestTypeResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_request_type(
    project_id: uuid.UUID,
    payload: RequestTypeCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> RequestTypeResponse:
    return RequestTypeResponse.model_validate(
        await project_service.create_request_type(db, current_user, project_id, payload)
    )
