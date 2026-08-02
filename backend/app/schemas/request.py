import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field, field_validator

from app.models.request import RequestPriority, RequestStatus
from app.schemas.common import ORMModel
from app.schemas.user import UserResponse


class ServiceRequestCreate(BaseModel):
    service_project_id: uuid.UUID
    request_type_id: uuid.UUID
    summary: str
    description: str | None = None
    priority: RequestPriority = RequestPriority.MEDIUM
    custom_fields: dict[str, Any] = Field(default_factory=dict)

    @field_validator("summary")
    @classmethod
    def valid_summary(cls, value: str) -> str:
        value = value.strip()
        if not 3 <= len(value) <= 255:
            raise ValueError("summary must contain between 3 and 255 characters")
        return value


class ServiceRequestUpdate(BaseModel):
    summary: str | None = None
    description: str | None = None
    priority: RequestPriority | None = None
    assignee_id: uuid.UUID | None = None

    @field_validator("summary")
    @classmethod
    def valid_optional_summary(cls, value: str | None) -> str:
        if value is None:
            raise ValueError("summary cannot be null")
        value = value.strip()
        if not 3 <= len(value) <= 255:
            raise ValueError("summary must contain between 3 and 255 characters")
        return value

    @field_validator("priority")
    @classmethod
    def valid_optional_priority(cls, value: RequestPriority | None) -> RequestPriority:
        if value is None:
            raise ValueError("priority cannot be null")
        return value


class TransitionRequest(BaseModel):
    status: RequestStatus


class CommentCreate(BaseModel):
    body: str
    is_internal: bool = False

    @field_validator("body")
    @classmethod
    def valid_body(cls, value: str) -> str:
        value = value.strip()
        if not value or len(value) > 10000:
            raise ValueError("comment must contain between 1 and 10000 characters")
        return value


class CommentResponse(ORMModel):
    id: uuid.UUID
    request_id: uuid.UUID
    author: UserResponse
    body: str
    is_internal: bool
    created_at: datetime


class ServiceRequestResponse(ORMModel):
    id: uuid.UUID
    organization_id: uuid.UUID
    service_project_id: uuid.UUID
    request_type_id: uuid.UUID
    sequence_number: int
    key: str
    summary: str
    description: str | None
    priority: RequestPriority
    status: RequestStatus
    custom_fields: dict[str, Any]
    reporter: UserResponse
    assignee: UserResponse | None
    due_at: datetime | None
    resolved_at: datetime | None
    first_response_at: datetime | None
    created_at: datetime
    updated_at: datetime


class ServiceRequestDetail(ServiceRequestResponse):
    comments: list[CommentResponse]
