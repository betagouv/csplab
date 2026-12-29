from uuid import UUID

from django.db import transaction
from django.utils import timezone

from application.commons.services.log_action import log_action
from application.identite.context_services.permission_service import (
    PermissionService,
)
from application.recruteur.context_services.recrutement_agent_service import (
    RecrutementAgentService,
)
from domain.identite.value_objects.permission_action import PermissionAction
from infrastructure.django_apps.commons.enums import (
    ActorType,
    AuditAction,
    AuditDetailType,
    ObjectType,
)
from infrastructure.django_apps.recruteur.models.recrutement import (
    RecrutementAgentModel,
)
from infrastructure.django_apps.users.models import UserModel


def revoke_recrutement_agent(
    *,
    organisme_id: UUID,
    recrutement_id: UUID,
    agent_id: UUID,
    utilisateur: UserModel,
) -> RecrutementAgentModel:
    permissions = PermissionService()
    demandeur_role = permissions.authorize(
        action=PermissionAction.REVOKE_RECRUTEMENT_AGENT,
        utilisateur=utilisateur,
        organisme_id=organisme_id,
        recrutement_id=recrutement_id,
    )

    contexte = RecrutementAgentService(
        organisme_id=organisme_id, recrutement_id=recrutement_id
    )
    contexte.check_recrutement_belongs_to_organisme()
    # TODO : duplicate query — same OrganismeAgentModel table already queried inside
    # PermissionService.authorize() above (for the acting utilisateur rather
    # than this target agent_id); dedupe when refactoring to ADR-009
    contexte.check_agent_attached_to_organisme(agent_id)

    with transaction.atomic():
        recrutement_agent = contexte.get_active_member(agent_id, for_update=True)
        permissions.check_member_manageable(
            demandeur_role=demandeur_role,
            demandeur_id=utilisateur.username,
            member=recrutement_agent,
        )
        recrutement_agent.date_revocation = timezone.now()
        recrutement_agent.save(update_fields=["date_revocation", "updated_at"])
        log_action(
            actor_id=utilisateur.username,
            actor_type=ActorType.AGENT,
            object_type=ObjectType.RECRUTEMENT,
            object_id=recrutement_id,
            action=AuditAction.RECRUTEMENT_AGENT_REVOKED,
            details={"type": AuditDetailType.AGENT, "id": agent_id},
        )

    return recrutement_agent
