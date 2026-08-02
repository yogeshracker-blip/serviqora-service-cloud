import uuid

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.models.organization import OrganizationRole
from app.models.request import RequestStatus
from app.models.user import User
from app.schemas.common import AuditEventResponse
from app.schemas.request import (
    CommentCreate,
    CommentResponse,
    ServiceRequestCreate,
    ServiceRequestDetail,
    ServiceRequestResponse,
    ServiceRequestUpdate,
    TransitionRequest,
)
from app.services import request_service
from app.services.access_service import get_membership

router = APIRouter(prefix="/requests", tags=["Serviqora Request"])


@router.get("", response_model=list[ServiceRequestResponse])
async def list_requests(
    project_id: uuid.UUID | None = Query(default=None),
    request_status: RequestStatus | None = Query(default=None, alias="status"),
    mine: bool = Query(default=False),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[ServiceRequestResponse]:
    return [
        ServiceRequestResponse.model_validate(item)
        for item in await request_service.list_requests(
            db,
            current_user,
            project_id=project_id,
            request_status=request_status,
            mine=mine,
        )
    ]


@router.post("", response_model=ServiceRequestResponse, status_code=status.HTTP_201_CREATED)
async def create_request(
    payload: ServiceRequestCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ServiceRequestResponse:
    return ServiceRequestResponse.model_validate(
        await request_service.create_request(db, current_user, payload)
    )


@router.get("/{request_id}", response_model=ServiceRequestDetail)
async def get_request(
    request_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ServiceRequestDetail:
    request = await request_service.get_request(db, current_user, request_id)
    detail = ServiceRequestDetail.model_validate(request)
    membership = await get_membership(db, current_user.id, request.organization_id)
    if membership is not None and membership.role == OrganizationRole.CUSTOMER:
        detail.comments = [comment for comment in detail.comments if not comment.is_internal]
    return detail


@router.patch("/{request_id}", response_model=ServiceRequestResponse)
async def update_request(
    request_id: uuid.UUID,
    payload: ServiceRequestUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ServiceRequestResponse:
    return ServiceRequestResponse.model_validate(
        await request_service.update_request(db, current_user, request_id, payload)
    )


@router.post("/{request_id}/transitions", response_model=ServiceRequestResponse)
async def transition_request(
    request_id: uuid.UUID,
    payload: TransitionRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ServiceRequestResponse:
    return ServiceRequestResponse.model_validate(
        await request_service.transition_request(db, current_user, request_id, payload.status)
    )


@router.post(
    "/{request_id}/comments", response_model=CommentResponse, status_code=status.HTTP_201_CREATED
)
async def add_comment(
    request_id: uuid.UUID,
    payload: CommentCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> CommentResponse:
    return CommentResponse.model_validate(
        await request_service.add_comment(
            db,
            current_user,
            request_id,
            payload,
        )
    )


@router.get("/{request_id}/audit", response_model=list[AuditEventResponse])
async def audit_history(
    request_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[AuditEventResponse]:
    return [
        AuditEventResponse.model_validate(item)
        for item in await request_service.list_audit_events(
            db,
            current_user,
            request_id,
        )
    ]
