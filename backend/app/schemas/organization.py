from datetime import datetime
import uuid

from pydantic import BaseModel, EmailStr

from app.models.organization import OrganizationRole
from app.schemas.common import ORMModel
from app.schemas.user import UserResponse


class OrganizationResponse(ORMModel):
    id: uuid.UUID
    name: str
    slug: str
    is_active: bool
    created_at: datetime


class MembershipResponse(ORMModel):
    organization: OrganizationResponse
    role: OrganizationRole


class AddOrganizationMemberRequest(BaseModel):
    email: EmailStr
    role: OrganizationRole


class OrganizationMemberResponse(ORMModel):
    id: uuid.UUID
    user: UserResponse
    role: OrganizationRole
    created_at: datetime
