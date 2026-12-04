from uuid import UUID

from django.db import transaction
from django.utils import timezone

from application.commons.services.log_action import log_action
from application.identite.context_services.permission_service import (
    PermissionService,
)
from domain.identite.value_objects.permission_action import PermissionAction
from domain.recruteur.errors.organisme_agent_errors import AgentNonRattache
from infrastructure.django_apps.commons.enums import ActorType, AuditAction, ObjectType
from infrastructure.django_apps.recruteur.models.organisme import OrganismeAgentModel
from infrastructure.django_apps.users.models import UserModel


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
            log_action(
                actor_id=utilisateur.username,
                actor_type=ActorType.AGENT,
                object_type=ObjectType.ORGANISME,
                object_id=organisme_id,
                action=AuditAction.ORGANISME_AGENT_REVOKED,
                details={"type": "agent", "id": agent_id},
            )
        try:
            return liaisons.with_agent_profile().get()
        except OrganismeAgentModel.DoesNotExist as exc:
            raise AgentNonRattache(organisme_id, agent_id) from exc
