from uuid import UUID

from ddd.aggregate_root import AggregateRoot
from ddd.domain_event import DomainEvent

from domain.commons.entities.audit_log import AuditLog
from domain.commons.repositories.audit_log_repository_interface import (
    IAuditLogRepository,
)


class AuditLogWriter:
    def __init__(self, repository: IAuditLogRepository) -> None:
        self._repository = repository

    def drain_events(
        self, *, actor_id: UUID, actor_type: str, aggregate: AggregateRoot
    ) -> None:
        for event in aggregate.collect_events():
            self._log_event(actor_id=actor_id, actor_type=actor_type, event=event)

    def _log_event(
        self, *, actor_id: UUID, actor_type: str, event: DomainEvent
    ) -> None:
        if event is None:
            return

        self._repository.store_log(
            AuditLog(
                event_id=event.event_id,
                occurred_at=event.occurred_at,
                actor_id=actor_id,
                actor_type=actor_type,
                object_type="candidature",
                object_id=event.aggregate_id,
                action=event.event_name,
            )
        )
