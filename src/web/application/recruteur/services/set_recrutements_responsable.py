from typing import TypedDict
from uuid import UUID, uuid4

from django.db import transaction
from django.utils import timezone

from application.commons.services.log_action import AuditLogDetails, log_action
from application.identite.context_services.agent_service import get_or_create_agent
from application.identite.context_services.permission_service import (
    PermissionService,
)
from application.recruteur.context_services.organisme_agent_service import (
    attach_agent_to_organisme,
)
from domain.identite.value_objects.permission_action import PermissionAction
from domain.recruteur.errors.recrutement_errors import RecrutementInexistant
from domain.recruteur.value_objects.roles import AgentRecrutementRole
from infrastructure.django_apps.commons.enums import (
    ActorType,
    AuditAction,
    AuditDetailType,
    ObjectType,
)
from infrastructure.django_apps.recruteur.models.recrutement import (
    RecrutementAgentModel,
    RecrutementModel,
)
from infrastructure.django_apps.users.models import UserModel


class RecrutementResponsableFailure(TypedDict):
    recrutement_id: UUID
    raison: str


class SetRecrutementsResponsableResult(TypedDict):
    reussites: list[UUID]
    echecs: list[RecrutementResponsableFailure]


def set_recrutements_responsable(
    *,
    organisme_id: UUID,
    recrutement_ids: list[UUID],
    email: str,
    utilisateur: UserModel,
) -> SetRecrutementsResponsableResult:
    PermissionService().authorize(
        action=PermissionAction.SET_RECRUTEMENTS_RESPONSABLE,
        utilisateur=utilisateur,
        organisme_id=organisme_id,
    )

    with transaction.atomic():
        existing_recrutement_ids = set(
            RecrutementModel.objects.by_organisme_and_recrutements(
                organisme_id, recrutement_ids
            ).values_list("pk", flat=True)
        )

        failures: list[RecrutementResponsableFailure] = [
            {"recrutement_id": rid, "raison": str(RecrutementInexistant(rid))}
            for rid in recrutement_ids
            if rid not in existing_recrutement_ids
        ]
        successes: list[UUID] = [
            rid for rid in recrutement_ids if rid in existing_recrutement_ids
        ]

        if not successes:
            return {"reussites": [], "echecs": failures}

        agent = get_or_create_agent(
            email=email, organisme_id=organisme_id, user=utilisateur
        )
        agent_id = agent.utilisateur_id
        attach_agent_to_organisme(
            organisme_id=organisme_id,
            agent=agent,
            utilisateur=utilisateur,
        )

        existing_agent_roles = {
            recrutement_agent.recrutement_id: recrutement_agent
            for recrutement_agent in (
                RecrutementAgentModel.objects.get_all_by_agent_and_recrutements(
                    agent_id, existing_recrutement_ids
                ).select_for_update()
            )
        }
        anciens_roles = {
            recrutement_id: recrutement_agent.role
            for recrutement_id, recrutement_agent in existing_agent_roles.items()
        }
        recrutements_revoques = {
            recrutement_id
            for recrutement_id, recrutement_agent in existing_agent_roles.items()
            if recrutement_agent.date_revocation is not None
        }

        roles_to_update = list(existing_agent_roles.values())
        for recrutement_agent in roles_to_update:
            recrutement_agent.role = AgentRecrutementRole.RESPONSABLE.value
            recrutement_agent.date_revocation = None
            recrutement_agent.updated_at = timezone.now()

        roles_to_create = [
            RecrutementAgentModel(
                id=uuid4(),
                recrutement_id=recrutement_id,
                agent_id=agent_id,
                role=AgentRecrutementRole.RESPONSABLE.value,
            )
            for recrutement_id in successes
            if recrutement_id not in existing_agent_roles
        ]

        if roles_to_update:
            RecrutementAgentModel.objects.bulk_update(
                roles_to_update, ["role", "date_revocation", "updated_at"]
            )
        if roles_to_create:
            RecrutementAgentModel.objects.bulk_create(roles_to_create)

        for recrutement_id in successes:
            details: AuditLogDetails = {
                "type": AuditDetailType.AGENT,
                "id": agent_id,
                "role": AgentRecrutementRole.RESPONSABLE.value,
            }
            if recrutement_id in recrutements_revoques:
                action = AuditAction.RECRUTEMENT_AGENT_REINSTATED
            elif recrutement_id in existing_agent_roles:
                action = AuditAction.RECRUTEMENT_AGENT_UPDATED
                ancien_role = anciens_roles[recrutement_id]
                if ancien_role != details["role"]:
                    details["old_role"] = ancien_role
            else:
                action = AuditAction.RECRUTEMENT_AGENT_ADDED
            log_action(
                actor_id=utilisateur.username,
                actor_type=ActorType.AGENT,
                object_type=ObjectType.RECRUTEMENT,
                object_id=recrutement_id,
                action=action,
                details=details,
            )

    return {"reussites": successes, "echecs": failures}
