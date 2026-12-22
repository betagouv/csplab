from uuid import UUID

from django.db import transaction
from django.utils import timezone

from application.commons.services.log_action import log_action
from application.identite.context_services.permission_service import (
    PermissionService,
)
from domain.identite.value_objects.permission_action import PermissionAction
from domain.recruteur.errors.organisme_agent_errors import AgentNonRattache
from infrastructure.django_apps.commons.enums import (
    ActorType,
    AuditAction,
    AuditDetailCause,
    AuditDetailType,
    AuditRelatedType,
    ObjectType,
)
from infrastructure.django_apps.recruteur.models.organisme import OrganismeAgentModel
from infrastructure.django_apps.recruteur.models.recrutement import (
    RecrutementAgentModel,
)
from infrastructure.django_apps.tag.models import RecrutementAgentTagModel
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
    PermissionService().check_not_own_organisme_role(
        utilisateur=utilisateur, agent_id=agent_id
    )

    liaisons = OrganismeAgentModel.objects.any_status_by_organisme_and_agent(
        organisme_id, agent_id
    )
    with transaction.atomic():
        now = timezone.now()
        if liaisons.active().update(date_revocation=now, updated_at=now):
            log_action(
                actor_id=utilisateur.username,
                actor_type=ActorType.AGENT,
                object_type=ObjectType.ORGANISME,
                object_id=organisme_id,
                action=AuditAction.ORGANISME_AGENT_REVOKED,
                details={"type": AuditDetailType.AGENT, "id": agent_id},
            )
            membres = list(
                RecrutementAgentModel.objects.active_by_agent_in_organisme(
                    agent_id, organisme_id
                )
                .select_for_update(of=("self",))
                .values_list("pk", "recrutement_id")
            )
            membre_ids = [pk for pk, _ in membres]
            etiquettes = RecrutementAgentTagModel.objects.by_members(membre_ids)
            retraits = list(
                etiquettes.values_list(
                    "recrutement_agent__recrutement_id", "tag_id", "tag__name"
                )
            )
            etiquettes.delete()
            RecrutementAgentModel.objects.filter(pk__in=membre_ids).update(
                date_revocation=now, updated_at=now
            )
            for _, recrutement_id in membres:
                log_action(
                    actor_id=utilisateur.username,
                    actor_type=ActorType.AGENT,
                    object_type=ObjectType.RECRUTEMENT,
                    object_id=recrutement_id,
                    action=AuditAction.RECRUTEMENT_AGENT_REVOKED,
                    details={
                        "type": AuditDetailType.AGENT,
                        "id": agent_id,
                        "cause": AuditDetailCause.REVOCATION,
                    },
                )
            for recrutement_id, tag_id, name in retraits:
                log_action(
                    actor_id=utilisateur.username,
                    actor_type=ActorType.AGENT,
                    object_type=ObjectType.RECRUTEMENT,
                    object_id=recrutement_id,
                    action=AuditAction.RECRUTEMENT_AGENT_TAG_DETACHED,
                    details={
                        "type": AuditDetailType.TAG,
                        "id": tag_id,
                        "name": name,
                        "related_type": AuditRelatedType.AGENT,
                        "related_id": agent_id,
                    },
                )
        try:
            return liaisons.with_agent_profile().get()
        except OrganismeAgentModel.DoesNotExist as exc:
            raise AgentNonRattache(organisme_id, agent_id) from exc
