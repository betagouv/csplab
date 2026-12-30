from uuid import UUID, uuid4

from django.db import transaction

from application.commons.services.log_action import log_action
from application.identite.context_services.agent_service import get_or_create_agent
from application.identite.context_services.permission_service import (
    PermissionService,
)
from application.recruteur.context_services.organisme_agent_service import (
    attach_agent_to_organisme,
)
from application.recruteur.context_services.recrutement_agent_service import (
    RecrutementAgentService,
)
from application.recruteur.services.list_recrutement_agents import (
    authorized_actions_of_member,
)
from domain.identite.errors.organisme_permission_errors import OperationOrganismeRefusee
from domain.identite.value_objects.permission_action import PermissionAction
from domain.recruteur.value_objects.roles import AgentOrganismeRole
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


def add_recrutement_agent(
    *,
    organisme_id: UUID,
    recrutement_id: UUID,
    email: str,
    role: str,
    utilisateur: UserModel,
) -> RecrutementAgentModel:
    permissions = PermissionService()
    demandeur_role = permissions.authorize(
        action=PermissionAction.ADD_RECRUTEMENT_AGENT,
        utilisateur=utilisateur,
        organisme_id=organisme_id,
        recrutement_id=recrutement_id,
    )
    if demandeur_role is None:
        raise OperationOrganismeRefusee()

    permissions.check_role_grantable(demandeur_role=demandeur_role, role=role)

    contexte = RecrutementAgentService(
        organisme_id=organisme_id, recrutement_id=recrutement_id
    )
    contexte.check_recrutement_belongs_to_organisme()

    with transaction.atomic():
        agent = get_or_create_agent(
            email=email, organisme_id=organisme_id, user=utilisateur
        )
        contexte.check_agent_not_active_member(agent.utilisateur_id)
        if demandeur_role != AgentOrganismeRole.SUPERVISEUR:
            contexte.check_agent_not_revoked_from_organisme(agent.utilisateur_id)

        attach_agent_to_organisme(
            organisme_id=organisme_id, agent=agent, utilisateur=utilisateur
        )
        recrutement_agent, created = RecrutementAgentModel.objects.update_or_create(
            recrutement_id=recrutement_id,
            agent=agent,
            defaults={"role": role, "date_revocation": None},
            create_defaults={"id": uuid4(), "role": role},
        )
        log_action(
            actor_id=utilisateur.username,
            actor_type=ActorType.AGENT,
            object_type=ObjectType.RECRUTEMENT,
            object_id=recrutement_id,
            action=AuditAction.RECRUTEMENT_AGENT_ADDED
            if created
            else AuditAction.RECRUTEMENT_AGENT_REINSTATED,
            details={
                "type": AuditDetailType.AGENT,
                "id": agent.utilisateur_id,
                "role": role,
            },
        )

    recrutement_agent.authorized_actions = authorized_actions_of_member(  # type: ignore[attr-defined]
        recrutement_agent, demandeur_role=demandeur_role, utilisateur=utilisateur
    )
    return recrutement_agent
