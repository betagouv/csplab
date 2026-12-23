from uuid import UUID

from django.db import transaction
from django.utils import timezone

from application.commons.services.log_action import AuditLogDetails, log_action
from application.identite.context_services.permission_service import (
    PermissionService,
)
from domain.identite.value_objects.permission_action import PermissionAction
from domain.recruteur.errors.organisme_agent_errors import AgentNonRattache
from domain.recruteur.value_objects.roles import AgentOrganismeRole
from infrastructure.django_apps.commons.enums import (
    ActorType,
    AuditAction,
    AuditDetailType,
    ObjectType,
)
from infrastructure.django_apps.recruteur.models.organisme import OrganismeAgentModel
from infrastructure.django_apps.users.models import UserModel


def update_organisme_agent(
    *,
    organisme_id: UUID,
    agent_id: UUID,
    role: AgentOrganismeRole,
    utilisateur: UserModel,
) -> OrganismeAgentModel:
    PermissionService().authorize(
        action=PermissionAction.UPDATE_ORGANISME_AGENT,
        utilisateur=utilisateur,
        organisme_id=organisme_id,
    )
    PermissionService().check_not_own_organisme_role(
        utilisateur=utilisateur, agent_id=agent_id
    )

    liaisons = OrganismeAgentModel.objects.any_status_by_organisme_and_agent(
        organisme_id, agent_id
    )
    with transaction.atomic():
        ancien_role = (
            liaisons.select_for_update().values_list("role", flat=True).first()
        )
        if ancien_role is None:
            raise AgentNonRattache(organisme_id, agent_id)
        liaisons.update(role=role.value, updated_at=timezone.now())
        details: AuditLogDetails = {
            "type": AuditDetailType.AGENT,
            "id": agent_id,
            "role": role.value,
        }
        if ancien_role != role.value:
            details["old_role"] = ancien_role
        log_action(
            actor_id=utilisateur.username,
            actor_type=ActorType.AGENT,
            object_type=ObjectType.ORGANISME,
            object_id=organisme_id,
            action=AuditAction.ORGANISME_AGENT_ROLE_UPDATED,
            details=details,
        )
        return liaisons.with_agent_profile().get()
