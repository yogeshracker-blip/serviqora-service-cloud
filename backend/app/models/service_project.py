from __future__ import annotations

import uuid
from enum import StrEnum
from typing import TYPE_CHECKING, Any

from sqlalchemy import (
    JSON,
    Boolean,
    Enum,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    Uuid,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base
from app.models.common import TimestampMixin, UUIDPrimaryKeyMixin

__all__ = ["ProjectTemplate", "ServiceProject", "RequestType"]

if TYPE_CHECKING:
    from app.models.organization import Organization
    from app.models.request import ServiceRequest


class ProjectTemplate(StrEnum):
    IT_SERVICE = "IT_SERVICE"
    EMPLOYEE_SERVICE = "EMPLOYEE_SERVICE"
    CUSTOMER_SERVICE = "CUSTOMER_SERVICE"
    SECURITY_OPERATIONS = "SECURITY_OPERATIONS"
    CLOUD_OPERATIONS = "CLOUD_OPERATIONS"


class ServiceProject(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "service_projects"
    __table_args__ = (
        UniqueConstraint("organization_id", "key", name="uq_service_project_org_key"),
    )

    organization_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), index=True
    )
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    key: Mapped[str] = mapped_column(String(12), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    template: Mapped[ProjectTemplate] = mapped_column(
        Enum(ProjectTemplate, native_enum=False), default=ProjectTemplate.IT_SERVICE
    )
    portal_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    request_counter: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    organization: Mapped[Organization] = relationship(back_populates="service_projects")
    request_types: Mapped[list[RequestType]] = relationship(
        back_populates="service_project", cascade="all, delete-orphan"
    )
    requests: Mapped[list[ServiceRequest]] = relationship(
        back_populates="service_project", cascade="all, delete-orphan"
    )


class RequestType(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "request_types"
    __table_args__ = (
        UniqueConstraint("service_project_id", "name", name="uq_request_type_project_name"),
    )

    service_project_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("service_projects.id", ondelete="CASCADE"), index=True
    )
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    icon: Mapped[str] = mapped_column(String(40), default="request", nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    form_schema: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)

    service_project: Mapped[ServiceProject] = relationship(back_populates="request_types")
    requests: Mapped[list[ServiceRequest]] = relationship(back_populates="request_type")
