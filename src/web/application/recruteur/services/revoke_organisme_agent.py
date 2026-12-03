from uuid import UUID

from ddd.entity import Entity
from django.db import transaction
from django.utils import timezone

from application.identite.context_services.permission_service import (
    PermissionService,
)
from domain.commons.services.audit_log_writer import AuditLogWriter
from domain.identite.value_objects.permission_action import PermissionAction
from domain.recruteur.errors.organisme_agent_errors import AgentNonRattache
from infrastructure.django_apps.recruteur.models.organisme import OrganismeAgentModel
from infrastructure.django_apps.users.models import UserModel
from infrastructure.repositories.commons.postgres_audit_log_repository import (
    PostgresAuditLogRepository,
)


def revoke_organisme_agent(
    *,
    organisme_id: UUID,
    agent_id: UUID,
    utilisateur: UserModel,
) -> OrganismeAgentModel:
    PermissionService().authorize(
        action=PermissionAction.REVOKE_ORGANISME_AGENT,
        utilisateur=utilisateur,
        organisme_id=organisme_id,
    )

    liaisons = OrganismeAgentModel.objects.any_status_by_organisme_and_agent(
        organisme_id, agent_id
    )
    with transaction.atomic():
        if liaisons.active().update(date_revocation=timezone.now()):
            AuditLogWriter(repository=PostgresAuditLogRepository()).log_action(
                utilisateur_id=utilisateur.username,
                entity=Entity(entity_id=agent_id),
                ressource_kind="AgentOrganisme",
                event_name="AgentOrganismeRoleRevoque",
            )
        try:
            return liaisons.with_agent_profile().get()
        except OrganismeAgentModel.DoesNotExist as exc:
            raise AgentNonRattache(organisme_id, agent_id) from exc
