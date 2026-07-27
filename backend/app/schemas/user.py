from datetime import datetime
import uuid

from pydantic import EmailStr

from app.schemas.common import ORMModel


class UserResponse(ORMModel):
    id: uuid.UUID
    full_name: str
    email: EmailStr
    job_title: str | None
    is_active: bool
    is_email_verified: bool
    created_at: datetime
