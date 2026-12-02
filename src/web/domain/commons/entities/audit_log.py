from dataclasses import dataclass, field
from datetime import datetime
from typing import Any
from uuid import UUID

from ddd.entity import Entity


@dataclass(kw_only=True)
class AuditLog(Entity):
    event_id: UUID | None
    occurred_at: datetime
    actor_id: UUID
    actor_type: str
    object_type: str
    object_id: UUID
    action: str
    details: dict[str, Any] = field(default_factory=dict)
