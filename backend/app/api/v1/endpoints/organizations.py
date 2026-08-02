import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.models.organization import OrganizationMembership, OrganizationRole
from app.models.user import User
from app.schemas.organization import (
    AddOrganizationMemberRequest,
    MembershipResponse,
    OrganizationMemberResponse,
)
from app.services.access_service import MANAGER_ROLES, require_membership
from app.services.audit_service import record_event
from app.services.auth_service import get_memberships

router = APIRouter(prefix="/organizations", tags=["Organizations"])


@router.get("/memberships", response_model=list[MembershipResponse])
async def memberships(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[MembershipResponse]:
    items = await get_memberships(db, current_user.id)
    return [MembershipResponse.model_validate(item) for item in items]


@router.get("/{organization_id}/members", response_model=list[OrganizationMemberResponse])
async def list_organization_members(
    organization_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[OrganizationMemberResponse]:
    await require_membership(db, current_user.id, organization_id, MANAGER_ROLES)
    result = await db.scalars(
        select(OrganizationMembership)
        .options(selectinload(OrganizationMembership.user))
        .where(OrganizationMembership.organization_id == organization_id)
        .order_by(OrganizationMembership.created_at)
    )
    return [OrganizationMemberResponse.model_validate(item) for item in result.all()]


@router.post(
    "/{organization_id}/members",
    response_model=OrganizationMemberResponse,
    status_code=status.HTTP_201_CREATED,
)
async def add_organization_member(
    organization_id: uuid.UUID,
    payload: AddOrganizationMemberRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> OrganizationMemberResponse:
    actor_membership = await require_membership(
        db, current_user.id, organization_id, MANAGER_ROLES
    )
    if payload.role == OrganizationRole.OWNER and actor_membership.role != OrganizationRole.OWNER:
        raise HTTPException(status_code=403, detail="Only an owner can grant the owner role")
    user = await db.scalar(select(User).where(User.email == payload.email.lower()))
    if user is None:
        raise HTTPException(
            status_code=404,
            detail="The user must create a Serviqora account before being added",
        )
    membership = OrganizationMembership(
        organization_id=organization_id, user_id=user.id, role=payload.role
    )
    db.add(membership)
    try:
        await db.flush()
        await record_event(
            db,
            organization_id,
            current_user.id,
            "organization_membership",
            str(membership.id),
            "organization.member_added",
            {"user_id": str(user.id), "email": user.email, "role": payload.role.value},
        )
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status_code=409, detail="User is already a member") from None
    result = await db.scalar(
        select(OrganizationMembership)
        .options(selectinload(OrganizationMembership.user))
        .where(OrganizationMembership.id == membership.id)
    )
    if result is None:
        raise HTTPException(status_code=500, detail="Failed to retrieve created membership")
    return OrganizationMemberResponse.model_validate(result)
