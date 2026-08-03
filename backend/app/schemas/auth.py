from pydantic import BaseModel, EmailStr, field_validator

from app.schemas.organization import MembershipResponse
from app.schemas.user import UserResponse


class RegisterRequest(BaseModel):
    full_name: str
    email: EmailStr
    password: str
    company_name: str
    job_title: str | None = None

    @field_validator("full_name")
    @classmethod
    def validate_full_name(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 2 or len(value) > 100:
            raise ValueError("full_name must contain between 2 and 100 characters")
        return value

    @field_validator("company_name")
    @classmethod
    def validate_company_name(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 2 or len(value) > 150:
            raise ValueError("company_name must contain between 2 and 150 characters")
        return value

    @field_validator("password")
    @classmethod
    def password_strength(cls, value: str) -> str:
        checks = [
            len(value) >= 10,
            any(char.isupper() for char in value),
            any(char.islower() for char in value),
            any(char.isdigit() for char in value),
        ]
        if not all(checks):
            raise ValueError(
                "password must be at least 10 characters and include upper, lower, "
                "and numeric characters"
            )
        return value


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class SessionResponse(TokenResponse):
    user: UserResponse
    memberships: list[MembershipResponse]
