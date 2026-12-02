from uuid import UUID

from django.db.models import QuerySet

from application.commons.services.log_action import log_action
from application.identite.context_services.permission_service import (
    PermissionService,
)
from domain.identite.value_objects.permission_action import PermissionAction
from infrastructure.django_apps.commons.enums import ActorType, AuditAction, ObjectType
from infrastructure.django_apps.recruteur.models.organisme import OrganismeAgentModel
from infrastructure.django_apps.users.models import UserModel


def list_organisme_agents(
    *, organisme_id: UUID, utilisateur: UserModel
) -> QuerySet[OrganismeAgentModel]:
    PermissionService().authorize(
        action=PermissionAction.LIST_ORGANISME_AGENTS,
        utilisateur=utilisateur,
        organisme_id=organisme_id,
    )

    agents = (
        OrganismeAgentModel.objects.by_organisme(organisme_id)
        .active()
        .with_agent_profile()
    )
    log_action(
        actor_id=utilisateur.username,
        actor_type=ActorType.AGENT,
        object_type=ObjectType.ORGANISME,
        object_id=organisme_id,
        action=AuditAction.ORGANISME_AGENTS_LISTED,
    )
    return agents
