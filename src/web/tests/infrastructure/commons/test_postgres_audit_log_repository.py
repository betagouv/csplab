import pytest

from infrastructure.django_apps.commons.enums import AuditAction
from infrastructure.django_apps.commons.models import AuditLogModel
from infrastructure.factories.commons.audit_log_factory import AuditLogFactory
from infrastructure.repositories.commons.postgres_audit_log_repository import (
    PostgresAuditLogRepository,
)


@pytest.fixture(name="repository")
def repository_fixture():
    return PostgresAuditLogRepository()


class TestStoreLog:
    def test_persists_audit_log(self, db, repository):
        audit_log = AuditLogFactory.create_entity()

        repository.store_log(audit_log)

        saved = AuditLogModel.objects.get()
        assert (
            saved.id,
            saved.event_id,
            saved.occurred_at,
            saved.actor_id,
            saved.actor_type,
            saved.object_type,
            saved.object_id,
            saved.action,
            saved.details,
        ) == (
            audit_log.entity_id,
            audit_log.event_id,
            audit_log.occurred_at,
            audit_log.actor_id,
            audit_log.actor_type,
            audit_log.object_type,
            audit_log.object_id,
            audit_log.action,
            audit_log.details,
        )

    def test_multiple_logs_are_independent(self, db, repository):
        actions = [
            AuditAction.AGENT_PROFILE_CREATED,
            AuditAction.CANDIDATURE_FILE_INITIALIZED,
        ]
        for action in actions:
            repository.store_log(AuditLogFactory.create_entity(action=action))

        assert AuditLogModel.objects.count() == 2  # noqa: PLR2004
