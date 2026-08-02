from typing import Literal, cast

from fastapi import APIRouter, Cookie, Depends, Request, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.db.session import get_db
from app.models.user import User
from app.schemas.auth import LoginRequest, RegisterRequest, SessionResponse
from app.schemas.organization import MembershipResponse
from app.schemas.user import UserResponse
from app.services import auth_service

router = APIRouter(prefix="/auth", tags=["Authentication"])
COOKIE_NAME = "serviqora_refresh_token"
COOKIE_PATH = f"{settings.API_V1_STR}/auth"


def _client_ip(request: Request) -> str | None:
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else None


def _set_refresh_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        key=COOKIE_NAME,
        value=token,
        httponly=True,
        secure=settings.COOKIE_SECURE,
        samesite=cast(Literal["lax", "strict", "none"] | None, settings.COOKIE_SAMESITE),
        path=COOKIE_PATH,
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 86400,
    )


async def _session_response(db: AsyncSession, user: User, access_token: str) -> SessionResponse:
    memberships = await auth_service.get_memberships(db, user.id)
    return SessionResponse(
        access_token=access_token,
        user=UserResponse.model_validate(user),
        memberships=[MembershipResponse.model_validate(item) for item in memberships],
    )


@router.post("/register", response_model=SessionResponse, status_code=status.HTTP_201_CREATED)
async def register(
    payload: RegisterRequest,
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db),
) -> SessionResponse:
    user, access_token, refresh_token = await auth_service.register_user(
        payload,
        db,
        user_agent=request.headers.get("user-agent"),
        ip_address=_client_ip(request),
    )
    _set_refresh_cookie(response, refresh_token)
    return await _session_response(db, user, access_token)


@router.post("/login", response_model=SessionResponse)
async def login(
    payload: LoginRequest,
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db),
) -> SessionResponse:
    user, access_token, refresh_token = await auth_service.login_user(
        payload,
        db,
        user_agent=request.headers.get("user-agent"),
        ip_address=_client_ip(request),
    )
    _set_refresh_cookie(response, refresh_token)
    return await _session_response(db, user, access_token)


@router.post("/refresh", response_model=SessionResponse)
async def refresh(
    request: Request,
    response: Response,
    refresh_token: str | None = Cookie(default=None, alias=COOKIE_NAME),
    db: AsyncSession = Depends(get_db),
) -> SessionResponse:
    if not refresh_token:
        from fastapi import HTTPException

        raise HTTPException(status_code=401, detail="Refresh token missing")
    user, access_token, new_refresh_token = await auth_service.rotate_refresh_token(
        refresh_token,
        db,
        user_agent=request.headers.get("user-agent"),
        ip_address=_client_ip(request),
    )
    _set_refresh_cookie(response, new_refresh_token)
    return await _session_response(db, user, access_token)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    response: Response,
    refresh_token: str | None = Cookie(default=None, alias=COOKIE_NAME),
    db: AsyncSession = Depends(get_db),
) -> None:
    await auth_service.revoke_refresh_token(refresh_token, db)
    response.delete_cookie(key=COOKIE_NAME, path=COOKIE_PATH)
