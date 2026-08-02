import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class MessageResponse(BaseModel):
    message: str


class AuditEventResponse(ORMModel):
    id: uuid.UUID
    actor_id: uuid.UUID | None
    entity_type: str
    entity_id: str
    action: str
    event_data: dict[str, Any]
    created_at: datetime
