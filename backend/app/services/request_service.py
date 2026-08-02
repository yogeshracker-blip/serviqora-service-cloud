import uuid
from datetime import UTC, datetime, timedelta

from fastapi import HTTPException
from sqlalchemy import and_, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.audit import AuditEvent
from app.models.organization import OrganizationMembership, OrganizationRole
from app.models.request import RequestComment, RequestPriority, RequestStatus, ServiceRequest
from app.models.service_project import RequestType, ServiceProject
from app.models.user import User
from app.schemas.request import CommentCreate, ServiceRequestCreate, ServiceRequestUpdate
from app.services.access_service import (
    AGENT_ROLES,
    ELEVATED_ROLES,
    get_membership,
    require_membership,
)
from app.services.audit_service import record_event

SLA_TARGET_HOURS = {
    RequestPriority.CRITICAL: 4,
    RequestPriority.HIGH: 8,
    RequestPriority.MEDIUM: 24,
    RequestPriority.LOW: 72,
}

ALLOWED_TRANSITIONS: dict[RequestStatus, set[RequestStatus]] = {
    RequestStatus.OPEN: {RequestStatus.TRIAGED, RequestStatus.IN_PROGRESS, RequestStatus.CANCELLED},
    RequestStatus.TRIAGED: {
        RequestStatus.IN_PROGRESS,
        RequestStatus.WAITING_FOR_APPROVAL,
        RequestStatus.CANCELLED,
    },
    RequestStatus.IN_PROGRESS: {
        RequestStatus.WAITING_FOR_CUSTOMER,
        RequestStatus.WAITING_FOR_APPROVAL,
        RequestStatus.RESOLVED,
        RequestStatus.CANCELLED,
    },
    RequestStatus.WAITING_FOR_CUSTOMER: {RequestStatus.IN_PROGRESS, RequestStatus.RESOLVED},
    RequestStatus.WAITING_FOR_APPROVAL: {RequestStatus.IN_PROGRESS, RequestStatus.CANCELLED},
    RequestStatus.RESOLVED: {RequestStatus.CLOSED, RequestStatus.OPEN},
    RequestStatus.CLOSED: {RequestStatus.OPEN},
    RequestStatus.CANCELLED: {RequestStatus.OPEN},
}

REQUEST_LOAD = (
    selectinload(ServiceRequest.reporter),
    selectinload(ServiceRequest.assignee),
)
DETAIL_LOAD = REQUEST_LOAD + (
    selectinload(ServiceRequest.comments).selectinload(RequestComment.author),
)


async def _accessible_request(
    db: AsyncSession, user: User, request_id: uuid.UUID, detail: bool = False
) -> tuple[ServiceRequest, OrganizationMembership]:
    statement = select(ServiceRequest).where(
        ServiceRequest.id == request_id, ServiceRequest.is_deleted.is_(False)
    )
    for option in DETAIL_LOAD if detail else REQUEST_LOAD:
        statement = statement.options(option)
    request = await db.scalar(statement)
    if request is None:
        raise HTTPException(status_code=404, detail="Request not found")
    membership = await require_membership(db, user.id, request.organization_id)
    if membership.role == OrganizationRole.CUSTOMER and request.reporter_id != user.id:
        raise HTTPException(status_code=403, detail="Request access denied")
    return request, membership


async def list_requests(
    db: AsyncSession,
    user: User,
    project_id: uuid.UUID | None = None,
    request_status: RequestStatus | None = None,
    mine: bool = False,
) -> list[ServiceRequest]:
    memberships = list(
        (
            await db.scalars(
                select(OrganizationMembership).where(OrganizationMembership.user_id == user.id)
            )
        ).all()
    )
    if not memberships:
        return []
    all_org_ids = [membership.organization_id for membership in memberships]
    elevated_org_ids = [
        membership.organization_id
        for membership in memberships
        if membership.role in ELEVATED_ROLES
    ]
    visibility = or_(
        ServiceRequest.organization_id.in_(elevated_org_ids),
        and_(
            ServiceRequest.organization_id.in_(all_org_ids),
            ServiceRequest.reporter_id == user.id,
        ),
    )
    statement = (
        select(ServiceRequest)
        .options(*REQUEST_LOAD)
        .where(ServiceRequest.is_deleted.is_(False), visibility)
        .order_by(ServiceRequest.created_at.desc())
    )
    if project_id:
        statement = statement.where(ServiceRequest.service_project_id == project_id)
    if request_status:
        statement = statement.where(ServiceRequest.status == request_status)
    if mine:
        statement = statement.where(
            or_(ServiceRequest.reporter_id == user.id, ServiceRequest.assignee_id == user.id)
        )
    result = await db.scalars(statement)
    return list(result.all())


async def create_request(
    db: AsyncSession, user: User, payload: ServiceRequestCreate
) -> ServiceRequest:
    project = await db.scalar(
        select(ServiceProject)
        .where(ServiceProject.id == payload.service_project_id)
        .with_for_update()
    )
    if project is None:
        raise HTTPException(status_code=404, detail="Service project not found")
    await require_membership(db, user.id, project.organization_id)
    request_type = await db.scalar(
        select(RequestType).where(
            RequestType.id == payload.request_type_id,
            RequestType.service_project_id == project.id,
            RequestType.is_active.is_(True),
        )
    )
    if request_type is None:
        raise HTTPException(status_code=400, detail="Request type is not valid for this project")

    project.request_counter += 1
    request = ServiceRequest(
        organization_id=project.organization_id,
        reporter_id=user.id,
        sequence_number=project.request_counter,
        key=f"{project.key}-{project.request_counter}",
        due_at=datetime.now(UTC) + timedelta(hours=SLA_TARGET_HOURS[payload.priority]),
        **payload.model_dump(),
    )
    db.add(request)
    await db.flush()
    await record_event(
        db,
        organization_id=request.organization_id,
        actor_id=user.id,
        entity_type="service_request",
        entity_id=str(request.id),
        action="request.created",
        event_data={"key": request.key, "summary": request.summary},
    )
    await db.commit()
    return (await _accessible_request(db, user, request.id))[0]


async def get_request(db: AsyncSession, user: User, request_id: uuid.UUID) -> ServiceRequest:
    return (await _accessible_request(db, user, request_id, detail=True))[0]


async def update_request(
    db: AsyncSession, user: User, request_id: uuid.UUID, payload: ServiceRequestUpdate
) -> ServiceRequest:
    request, membership = await _accessible_request(db, user, request_id)
    values = payload.model_dump(exclude_unset=True)
    if membership.role == OrganizationRole.CUSTOMER:
        if (
            request.reporter_id != user.id
            or request.status not in {RequestStatus.OPEN, RequestStatus.TRIAGED}
        ):
            raise HTTPException(
                status_code=403,
                detail="Customer updates are no longer permitted",
            )
        forbidden = set(values) - {"summary", "description"}
        if forbidden:
            raise HTTPException(
                status_code=403,
                detail="Customers may update only summary and description",
            )
    elif membership.role not in AGENT_ROLES:
        raise HTTPException(status_code=403, detail="Role does not permit request updates")

    if "assignee_id" in values and values["assignee_id"] is not None:
        assignee_membership = await get_membership(
            db,
            values["assignee_id"],
            request.organization_id,
        )
        if (
            assignee_membership is None
            or assignee_membership.role not in AGENT_ROLES
        ):
            raise HTTPException(
                status_code=400,
                detail="Assignee must be an agent in this organization",
            )

    changed = {}
    for key, value in values.items():
        old_value = getattr(request, key)
        if old_value != value:
            setattr(request, key, value)
            changed[key] = {
                "from": str(old_value) if old_value is not None else None,
                "to": str(value) if value is not None else None,
            }
    if changed:
        await record_event(
            db,
            request.organization_id,
            user.id,
            "service_request",
            str(request.id),
            "request.updated",
            changed,
        )
        await db.commit()
    return (await _accessible_request(db, user, request.id))[0]


async def transition_request(
    db: AsyncSession, user: User, request_id: uuid.UUID, target: RequestStatus
) -> ServiceRequest:
    request, membership = await _accessible_request(db, user, request_id)
    if target not in ALLOWED_TRANSITIONS.get(request.status, set()):
        raise HTTPException(
            status_code=409,
            detail=f"Transition from {request.status.value} to {target.value} is not allowed",
        )
    if membership.role == OrganizationRole.CUSTOMER:
        allowed_customer = (
            request.status == RequestStatus.RESOLVED
            and target in {RequestStatus.CLOSED, RequestStatus.OPEN}
        ) or (
            request.status in {RequestStatus.OPEN, RequestStatus.TRIAGED}
            and target == RequestStatus.CANCELLED
        )
        if request.reporter_id != user.id or not allowed_customer:
            raise HTTPException(status_code=403, detail="Customer cannot perform this transition")
    elif membership.role not in AGENT_ROLES:
        raise HTTPException(status_code=403, detail="Role does not permit workflow transitions")

    old_status = request.status
    request.status = target
    if target == RequestStatus.RESOLVED:
        request.resolved_at = datetime.now(UTC)
    elif target == RequestStatus.OPEN:
        request.resolved_at = None
    await record_event(
        db,
        request.organization_id,
        user.id,
        "service_request",
        str(request.id),
        "request.transitioned",
        {"from": old_status.value, "to": target.value},
    )
    await db.commit()
    return (await _accessible_request(db, user, request.id))[0]


async def add_comment(
    db: AsyncSession, user: User, request_id: uuid.UUID, payload: CommentCreate
) -> RequestComment:
    request, membership = await _accessible_request(db, user, request_id)
    if payload.is_internal and membership.role not in AGENT_ROLES:
        raise HTTPException(status_code=403, detail="Only service agents can add internal notes")
    comment = RequestComment(
        request_id=request.id,
        author_id=user.id,
        body=payload.body,
        is_internal=payload.is_internal,
    )
    db.add(comment)
    if (
        not payload.is_internal
        and membership.role in AGENT_ROLES
        and request.first_response_at is None
    ):
        request.first_response_at = datetime.now(UTC)
    await db.flush()
    await record_event(
        db,
        request.organization_id,
        user.id,
        "service_request",
        str(request.id),
        "request.internal_note_added" if payload.is_internal else "request.comment_added",
        {"comment_id": str(comment.id)},
    )
    await db.commit()
    comment_result = await db.scalar(
        select(RequestComment)
        .options(selectinload(RequestComment.author))
        .where(RequestComment.id == comment.id)
    )
    if comment_result is None:
        raise HTTPException(status_code=500, detail="Failed to retrieve created comment")
    return comment_result


async def list_audit_events(
    db: AsyncSession, user: User, request_id: uuid.UUID
) -> list[AuditEvent]:
    request, membership = await _accessible_request(db, user, request_id)
    if membership.role == OrganizationRole.CUSTOMER:
        raise HTTPException(status_code=403, detail="Audit history is restricted to service staff")
    result = await db.scalars(
        select(AuditEvent)
        .where(
            AuditEvent.entity_type == "service_request",
            AuditEvent.entity_id == str(request.id),
        )
        .order_by(AuditEvent.created_at.desc())
    )
    return list(result.all())


async def dashboard_summary(db: AsyncSession, user: User) -> dict[str, int]:
    requests = await list_requests(db, user)
    waiting = {RequestStatus.WAITING_FOR_CUSTOMER, RequestStatus.WAITING_FOR_APPROVAL}
    return {
        "total_requests": len(requests),
        "open_requests": sum(
            item.status in {RequestStatus.OPEN, RequestStatus.TRIAGED}
            for item in requests
        ),
        "in_progress_requests": sum(
            item.status == RequestStatus.IN_PROGRESS
            for item in requests
        ),
        "waiting_requests": sum(
            item.status in waiting
            for item in requests
        ),
        "resolved_requests": sum(
            item.status in {RequestStatus.RESOLVED, RequestStatus.CLOSED}
            for item in requests
        ),
        "unassigned_requests": sum(
            item.assignee_id is None
            for item in requests
        ),
    }
