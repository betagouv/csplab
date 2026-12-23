from uuid import UUID, uuid4

from django.db import IntegrityError, transaction
from django.utils import timezone

from application.commons.services.log_action import log_action
from application.identite.context_services.permission_service import (
    PermissionService,
)
from application.recruteur.context_services.organisme_agent_service import (
    get_profil_agent,
)
from domain.identite.value_objects.permission_action import PermissionAction
from domain.recruteur.errors.organisme_agent_errors import AgentDejaRattache
from domain.recruteur.value_objects.roles import AgentOrganismeRole
from infrastructure.django_apps.commons.enums import (
    ActorType,
    AuditAction,
    AuditDetailType,
    ObjectType,
)
from infrastructure.django_apps.recruteur.models.organisme import OrganismeAgentModel
from infrastructure.django_apps.users.models import UserModel


def attach_organisme_agent(
    *,
    organisme_id: UUID,
    agent_id: UUID,
    role: AgentOrganismeRole,
    utilisateur: UserModel,
) -> OrganismeAgentModel:
    PermissionService().authorize(
        action=PermissionAction.ATTACH_ORGANISME_AGENT,
        utilisateur=utilisateur,
        organisme_id=organisme_id,
    )
    get_profil_agent(agent_id)

    liaisons = OrganismeAgentModel.objects.any_status_by_organisme_and_agent(
        organisme_id, agent_id
    )
    with transaction.atomic():
        if not liaisons.revoked().update(
            role=role.value, date_revocation=None, updated_at=timezone.now()
        ):
            try:
                OrganismeAgentModel.objects.create(
                    id=uuid4(),
                    organisme_id=organisme_id,
                    agent_id=agent_id,
                    role=role.value,
                )
            except IntegrityError as error:
                raise AgentDejaRattache(organisme_id, agent_id) from error
        log_action(
            actor_id=utilisateur.username,
            actor_type=ActorType.AGENT,
            object_type=ObjectType.ORGANISME,
            object_id=organisme_id,
            action=AuditAction.ORGANISME_AGENT_ATTACHED,
            details={"type": AuditDetailType.AGENT, "id": agent_id, "role": role.value},
        )
        return liaisons.with_agent_profile().get()
