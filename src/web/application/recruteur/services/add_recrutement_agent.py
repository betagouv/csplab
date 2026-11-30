from uuid import UUID, uuid4

from ddd.entity import Entity
from django.db import transaction

from application.identite.context_services.permission_service import (
    PermissionService,
)
from application.recruteur.context_services.organisme_agent_service import (
    attach_agent_to_organisme,
    get_profil_agent,
)
from application.recruteur.context_services.recrutement_agent_service import (
    RecrutementAgentService,
)
from application.recruteur.services.list_recrutement_agents import (
    authorized_actions_of_member,
)
from domain.commons.services.audit_log_writer import AuditLogWriter
from domain.identite.errors.organisme_permission_errors import OperationOrganismeRefusee
from domain.identite.value_objects.permission_action import PermissionAction
from domain.recruteur.value_objects.roles import AgentOrganismeRole
from infrastructure.django_apps.recruteur.models.recrutement import (
    RecrutementAgentModel,
)
from infrastructure.django_apps.users.models import UserModel
from infrastructure.repositories.commons.postgres_audit_log_repository import (
    PostgresAuditLogRepository,
)


def add_recrutement_agent(
    *,
    organisme_id: UUID,
    recrutement_id: UUID,
    agent_id: UUID,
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
    agent = get_profil_agent(agent_id)

    contexte = RecrutementAgentService(
        organisme_id=organisme_id, recrutement_id=recrutement_id
    )
    contexte.check_recrutement_belongs_to_organisme()
    contexte.check_agent_not_active_member(agent_id)
    if demandeur_role != AgentOrganismeRole.SUPERVISEUR:
        contexte.check_agent_not_revoked_from_organisme(agent_id)

    with transaction.atomic():
        attach_agent_to_organisme(
            organisme_id=organisme_id, agent=agent, utilisateur=utilisateur
        )
        recrutement_agent, created = RecrutementAgentModel.objects.update_or_create(
            recrutement_id=recrutement_id,
            agent=agent,
            defaults={"role": role, "date_revocation": None},
            create_defaults={"id": uuid4(), "role": role},
        )
        AuditLogWriter(repository=PostgresAuditLogRepository()).log_action(
            utilisateur_id=utilisateur.username,
            entity=Entity(entity_id=agent_id),
            ressource_kind="RecrutementAgent",
            event_name=(
                "AgentRecrutementAjoute" if created else "AgentRecrutementReintegre"
            ),
        )

    recrutement_agent.authorized_actions = authorized_actions_of_member(  # type: ignore[attr-defined]
        recrutement_agent, demandeur_role=demandeur_role, utilisateur=utilisateur
    )
    return recrutement_agent
