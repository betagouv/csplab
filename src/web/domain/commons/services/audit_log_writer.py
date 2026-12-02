from datetime import datetime, timezone
from uuid import UUID

from ddd.entity import Entity

from domain.commons.entities.audit_log import AuditLog
from domain.commons.repositories.audit_log_repository_interface import (
    IAuditLogRepository,
)


class AuditLogWriter:
    def __init__(self, repository: IAuditLogRepository) -> None:
        self._repository = repository

    def log_action(
        self,
        *,
        utilisateur_id: UUID,
        entity: Entity,
        ressource_kind: str,
        event_name: str,
    ) -> None:
        self._repository.store_log(
            AuditLog(
                event_id=None,
                occurred_at=datetime.now(tz=timezone.utc),
                utilisateur_id=utilisateur_id,
                ressource_kind=ressource_kind,
                ressource_id=entity.entity_id,
                event_name=event_name,
            )
        )
