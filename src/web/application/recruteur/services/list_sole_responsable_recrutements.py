from uuid import UUID

from django.db.models import QuerySet

from application.identite.context_services.permission_service import (
    PermissionService,
)
from domain.identite.value_objects.permission_action import PermissionAction
from infrastructure.django_apps.recruteur.models.recrutement import RecrutementModel
from infrastructure.django_apps.users.models import UserModel


def list_sole_responsable_recrutements(
    *,
    organisme_id: UUID,
    agent_id: UUID,
    utilisateur: UserModel,
) -> QuerySet[RecrutementModel]:
    PermissionService().authorize(
        action=PermissionAction.REVOKE_ORGANISME_AGENT,
        utilisateur=utilisateur,
        organisme_id=organisme_id,
    )
    PermissionService().check_not_own_organisme_role(
        utilisateur=utilisateur, agent_id=agent_id
    )

    return (
        RecrutementModel.objects.by_organisme(organisme_id)
        .actives()
        .by_sole_responsable(agent_id)
        .with_offre()
        .order_by("offre__title")
    )
