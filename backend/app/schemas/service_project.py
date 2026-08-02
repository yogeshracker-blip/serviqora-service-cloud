import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field, field_validator

from app.models.service_project import ProjectTemplate
from app.schemas.common import ORMModel


class ServiceProjectCreate(BaseModel):
    organization_id: uuid.UUID
    name: str
    key: str
    description: str | None = None
    template: ProjectTemplate = ProjectTemplate.IT_SERVICE

    @field_validator("name")
    @classmethod
    def valid_name(cls, value: str) -> str:
        value = value.strip()
        if not 2 <= len(value) <= 120:
            raise ValueError("name must contain between 2 and 120 characters")
        return value

    @field_validator("key")
    @classmethod
    def valid_key(cls, value: str) -> str:
        value = value.strip().upper()
        if not 2 <= len(value) <= 12 or not value.replace("_", "").isalnum():
            raise ValueError("key must be 2-12 alphanumeric characters")
        return value


class ServiceProjectResponse(ORMModel):
    id: uuid.UUID
    organization_id: uuid.UUID
    name: str
    key: str
    description: str | None
    template: ProjectTemplate
    portal_enabled: bool
    created_at: datetime
    updated_at: datetime


class RequestTypeCreate(BaseModel):
    name: str
    description: str | None = None
    icon: str = "request"
    form_schema: dict[str, Any] = Field(default_factory=dict)

    @field_validator("name")
    @classmethod
    def valid_request_type_name(cls, value: str) -> str:
        value = value.strip()
        if not 2 <= len(value) <= 120:
            raise ValueError("name must contain between 2 and 120 characters")
        return value


class RequestTypeResponse(ORMModel):
    id: uuid.UUID
    service_project_id: uuid.UUID
    name: str
    description: str | None
    icon: str
    is_active: bool
    form_schema: dict[str, Any]
