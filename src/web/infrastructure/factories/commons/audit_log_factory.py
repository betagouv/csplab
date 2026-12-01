from datetime import datetime, timezone
from uuid import UUID, uuid4

from domain.commons.entities.audit_log import AuditLog


class AuditLogFactory:
    @staticmethod
    def create_entity(
        actor_id: UUID | None = None,
        actor_type: str = "agent",
        action: str = "ProfilAgentCree",
        object_type: str = "utilisateur",
        object_id: UUID | None = None,
        occurred_at: datetime | None = None,
        event_id: UUID | None = None,
    ) -> AuditLog:
        return AuditLog(
            entity_id=uuid4(),
            event_id=event_id or uuid4(),
            occurred_at=occurred_at or datetime.now(tz=timezone.utc),
            actor_id=actor_id or uuid4(),
            actor_type=actor_type,
            action=action,
            object_type=object_type,
            object_id=object_id or uuid4(),
        )
