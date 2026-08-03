import re
import uuid
from datetime import UTC, datetime

from fastapi import HTTPException, status
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.security import (
    TokenError,
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    hash_token_identifier,
    verify_password,
)
from app.models.organization import Organization, OrganizationMembership, OrganizationRole
from app.models.session import RefreshSession
from app.models.user import User
from app.schemas.auth import LoginRequest, RegisterRequest


def _slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug[:65] or "workspace"


async def _unique_slug(db: AsyncSession, value: str) -> str:
    base = _slugify(value)
    candidate = base
    suffix = 1
    while await db.scalar(select(Organization.id).where(Organization.slug == candidate)):
        suffix += 1
        candidate = f"{base[:70]}-{suffix}"
    return candidate


async def _create_session(
    db: AsyncSession,
    user: User,
    user_agent: str | None,
    ip_address: str | None,
) -> tuple[str, str]:
    access_token = create_access_token(str(user.id))
    refresh_token, jti, expires_at = create_refresh_token(str(user.id))
    db.add(
        RefreshSession(
            user_id=user.id,
            token_hash=hash_token_identifier(jti),
            expires_at=expires_at,
            user_agent=user_agent,
            ip_address=ip_address,
        )
    )
    return access_token, refresh_token


async def register_user(
    payload: RegisterRequest,
    db: AsyncSession,
    user_agent: str | None = None,
    ip_address: str | None = None,
) -> tuple[User, str, str]:
    email = payload.email.lower()
    if await db.scalar(select(User.id).where(User.email == email)):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email is already registered",
        )

    user = User(
        full_name=payload.full_name,
        email=email,
        password_hash=hash_password(payload.password),
        job_title=payload.job_title,
    )
    organization = Organization(
        name=payload.company_name,
        slug=await _unique_slug(db, payload.company_name),
    )
    db.add_all([user, organization])
    await db.flush()
    db.add(
        OrganizationMembership(
            organization_id=organization.id,
            user_id=user.id,
            role=OrganizationRole.OWNER,
        )
    )
    access_token, refresh_token = await _create_session(
        db, user, user_agent=user_agent, ip_address=ip_address
    )
    await db.commit()
    await db.refresh(user)
    return user, access_token, refresh_token


async def login_user(
    payload: LoginRequest,
    db: AsyncSession,
    user_agent: str | None = None,
    ip_address: str | None = None,
) -> tuple[User, str, str]:
    user = await db.scalar(select(User).where(User.email == payload.email.lower()))
    if (
        user is None
        or not verify_password(payload.password, user.password_hash)
        or not user.is_active
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token, refresh_token = await _create_session(
        db, user, user_agent=user_agent, ip_address=ip_address
    )
    await db.commit()
    return user, access_token, refresh_token


async def rotate_refresh_token(
    raw_token: str,
    db: AsyncSession,
    user_agent: str | None = None,
    ip_address: str | None = None,
) -> tuple[User, str, str]:
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Refresh session is invalid or expired",
        headers={"code": "TOKEN_EXPIRED"},
    )
    try:
        payload = decode_token(raw_token)
        if payload.get("type") != "refresh":
            raise unauthorized
        user_id = uuid.UUID(str(payload.get("sub")))
        token_hash = hash_token_identifier(str(payload.get("jti")))
    except (TokenError, ValueError, TypeError):
        raise unauthorized from None

    session = await db.scalar(
        select(RefreshSession).where(RefreshSession.token_hash == token_hash).with_for_update()
    )
    now = datetime.now(UTC)
    if session is None or session.user_id != user_id:
        raise unauthorized
    if session.revoked_at is not None:
        # Reuse of a rotated token indicates possible theft. Revoke active sessions
        # for the account so the replacement token cannot be replayed by an attacker.
        await db.execute(
            update(RefreshSession)
            .where(
                RefreshSession.user_id == user_id,
                RefreshSession.revoked_at.is_(None),
            )
            .values(revoked_at=now)
        )
        await db.commit()
        raise unauthorized
    expires_at = session.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=UTC)
    if expires_at <= now:
        raise unauthorized

    user = await db.scalar(select(User).where(User.id == user_id, User.is_active.is_(True)))
    if user is None:
        raise unauthorized

    access_token = create_access_token(str(user.id))
    new_refresh_token, new_jti, new_expires_at = create_refresh_token(str(user.id))
    new_hash = hash_token_identifier(new_jti)
    session.revoked_at = now
    session.replaced_by_hash = new_hash
    db.add(
        RefreshSession(
            user_id=user.id,
            token_hash=new_hash,
            expires_at=new_expires_at,
            user_agent=user_agent,
            ip_address=ip_address,
        )
    )
    await db.commit()
    return user, access_token, new_refresh_token


async def revoke_refresh_token(raw_token: str | None, db: AsyncSession) -> None:
    if not raw_token:
        return
    try:
        payload = decode_token(raw_token)
        token_hash = hash_token_identifier(str(payload.get("jti")))
    except (TokenError, TypeError):
        return
    session = await db.scalar(select(RefreshSession).where(RefreshSession.token_hash == token_hash))
    if session is not None and session.revoked_at is None:
        session.revoked_at = datetime.now(UTC)
        await db.commit()


async def get_memberships(db: AsyncSession, user_id: uuid.UUID) -> list[OrganizationMembership]:
    result = await db.scalars(
        select(OrganizationMembership)
        .options(selectinload(OrganizationMembership.organization))
        .where(OrganizationMembership.user_id == user_id)
        .order_by(OrganizationMembership.created_at)
    )
    return list(result.all())
