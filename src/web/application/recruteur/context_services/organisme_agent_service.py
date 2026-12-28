from uuid import UUID, uuid4

from application.commons.services.log_action import log_action
from domain.identite.errors.agent_errors import ProfilAgentNexistePas
from domain.recruteur.value_objects.roles import AgentOrganismeRole
from infrastructure.django_apps.commons.enums import (
    ActorType,
    AuditAction,
    AuditDetailType,
    ObjectType,
)
from infrastructure.django_apps.recruteur.models.organisme import OrganismeAgentModel
from infrastructure.django_apps.users.models import ProfilAgentModel, UserModel


def get_profil_agent(agent_id: UUID) -> ProfilAgentModel:
    try:
        return ProfilAgentModel.objects.get(utilisateur__username=agent_id)
    except ProfilAgentModel.DoesNotExist as error:
        raise ProfilAgentNexistePas(agent_id) from error


def log_offre_role_change(
    *,
    organisme_id: UUID,
    agent_id: UUID,
    old_offre_role: str,
    offre_role: str,
    utilisateur: UserModel,
) -> None:
    """
    Must be called inside a transaction
    """
    log_action(
        actor_id=utilisateur.username,
        actor_type=ActorType.AGENT,
        object_type=ObjectType.ORGANISME,
        object_id=organisme_id,
        action=AuditAction.ORGANISME_AGENT_OFFRE_ROLE_UPDATED,
        details={
            "type": AuditDetailType.AGENT,
            "id": agent_id,
            "offre_role": offre_role,
            "old_offre_role": old_offre_role,
        },
    )


def attach_agent_to_organisme(
    *, organisme_id: UUID, agent: ProfilAgentModel, utilisateur: UserModel
) -> None:
    """
    Must be called inside a transaction
    """
    if OrganismeAgentModel.objects.by_organisme_and_agent(
        organisme_id, agent.utilisateur_id
    ).exists():
        return

    OrganismeAgentModel.objects.update_or_create(
        organisme_id=organisme_id,
        agent=agent,
        defaults={
            "role": AgentOrganismeRole.AGENT.value,
            "date_revocation": None,
        },
        create_defaults={
            "id": uuid4(),
            "role": AgentOrganismeRole.AGENT.value,
        },
    )
    log_action(
        actor_id=utilisateur.username,
        actor_type=ActorType.AGENT,
        object_type=ObjectType.ORGANISME,
        object_id=organisme_id,
        action=AuditAction.ORGANISME_AGENT_ATTACHED,
        details={
            "type": AuditDetailType.AGENT,
            "id": agent.utilisateur_id,
            "role": AgentOrganismeRole.AGENT.value,
        },
    )
