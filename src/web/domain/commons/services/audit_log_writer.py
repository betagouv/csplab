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

    # TODO(#2732): adaptateur temporaire (actor_type figé à "agent", donc faux pour
    # les acteurs candidats), retiré quand les appels passent à
    # application.commons.services.log_action.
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
                actor_id=utilisateur_id,
                actor_type="agent",
                object_type=ressource_kind,
                object_id=entity.entity_id,
                action=event_name,
            )
        )
