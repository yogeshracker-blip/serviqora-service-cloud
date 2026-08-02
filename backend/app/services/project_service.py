import uuid

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.organization import OrganizationMembership
from app.models.service_project import RequestType, ServiceProject
from app.models.user import User
from app.schemas.service_project import RequestTypeCreate, ServiceProjectCreate
from app.services.access_service import MANAGER_ROLES, require_membership
from app.services.audit_service import record_event

DEFAULT_REQUEST_TYPES = [
    ("Report an incident", "Something is broken or unavailable", "incident"),
    ("Request a service", "Request access, hardware, software, or another service", "request"),
    ("Ask a question", "Get help or information from the service team", "question"),
]


async def list_projects(db: AsyncSession, user: User) -> list[ServiceProject]:
    org_ids = select(OrganizationMembership.organization_id).where(
        OrganizationMembership.user_id == user.id
    )
    result = await db.scalars(
        select(ServiceProject)
        .where(ServiceProject.organization_id.in_(org_ids))
        .order_by(ServiceProject.name)
    )
    return list(result.all())


async def get_project(db: AsyncSession, user: User, project_id: uuid.UUID) -> ServiceProject:
    project = await db.get(ServiceProject, project_id)
    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Service project not found",
        )
    await require_membership(db, user.id, project.organization_id)
    return project


async def create_project(
    db: AsyncSession, user: User, payload: ServiceProjectCreate
) -> ServiceProject:
    await require_membership(db, user.id, payload.organization_id, MANAGER_ROLES)
    project = ServiceProject(**payload.model_dump())
    db.add(project)
    try:
        await db.flush()
        for name, description, icon in DEFAULT_REQUEST_TYPES:
            db.add(
                RequestType(
                    service_project_id=project.id,
                    name=name,
                    description=description,
                    icon=icon,
                    form_schema={"fields": ["summary", "description", "priority"]},
                )
            )
        await record_event(
            db,
            organization_id=project.organization_id,
            actor_id=user.id,
            entity_type="service_project",
            entity_id=str(project.id),
            action="service_project.created",
            event_data={"key": project.key, "name": project.name},
        )
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A service project with this key already exists in the organization",
        ) from None
    await db.refresh(project)
    return project


async def list_request_types(
    db: AsyncSession, user: User, project_id: uuid.UUID
) -> list[RequestType]:
    await get_project(db, user, project_id)
    result = await db.scalars(
        select(RequestType)
        .where(RequestType.service_project_id == project_id, RequestType.is_active.is_(True))
        .order_by(RequestType.name)
    )
    return list(result.all())


async def create_request_type(
    db: AsyncSession, user: User, project_id: uuid.UUID, payload: RequestTypeCreate
) -> RequestType:
    project = await get_project(db, user, project_id)
    await require_membership(db, user.id, project.organization_id, MANAGER_ROLES)
    request_type = RequestType(service_project_id=project.id, **payload.model_dump())
    db.add(request_type)
    try:
        await db.flush()
        await record_event(
            db,
            organization_id=project.organization_id,
            actor_id=user.id,
            entity_type="request_type",
            entity_id=str(request_type.id),
            action="request_type.created",
            event_data={"name": request_type.name},
        )
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status_code=409, detail="Request type name already exists") from None
    await db.refresh(request_type)
    return request_type
