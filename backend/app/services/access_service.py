import uuid

from fastapi import HTTPException, status

# db.scalar currently narrows to correct type; no cast required
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.organization import OrganizationMembership, OrganizationRole

ELEVATED_ROLES = {
    OrganizationRole.OWNER,
    OrganizationRole.ADMIN,
    OrganizationRole.AGENT,
    OrganizationRole.APPROVER,
}
MANAGER_ROLES = {OrganizationRole.OWNER, OrganizationRole.ADMIN}
AGENT_ROLES = {OrganizationRole.OWNER, OrganizationRole.ADMIN, OrganizationRole.AGENT}


async def get_membership(
    db: AsyncSession, user_id: uuid.UUID, organization_id: uuid.UUID
) -> OrganizationMembership | None:
    statement = (
        select(OrganizationMembership)
        .options(selectinload(OrganizationMembership.organization))
        .where(
            OrganizationMembership.user_id == user_id,
            OrganizationMembership.organization_id == organization_id,
        )
    )
    result = await db.scalar(statement)
    return result


async def require_membership(
    db: AsyncSession,
    user_id: uuid.UUID,
    organization_id: uuid.UUID,
    allowed_roles: set[OrganizationRole] | None = None,
) -> OrganizationMembership:
    membership = await get_membership(db, user_id, organization_id)
    if membership is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Organization access denied",
        )
    if allowed_roles is not None and membership.role not in allowed_roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Role does not permit this action",
        )
    return membership
