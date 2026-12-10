from uuid import UUID

from application.identite.context_services.permission_service import (
    PermissionService,
)
from domain.identite.value_objects.permission_action import PermissionAction
from infrastructure.django_apps.commons.models import AuditLogModel, AuditLogQuerySet
from infrastructure.django_apps.recruteur.models.recrutement import RecrutementModel
from infrastructure.django_apps.users.models import UserModel


def list_organisme_logs(
    *, organisme_id: UUID, utilisateur: UserModel
) -> AuditLogQuerySet:
    PermissionService().authorize(
        action=PermissionAction.LIST_ORGANISME_LOGS,
        utilisateur=utilisateur,
        organisme_id=organisme_id,
    )

    recrutement_ids = RecrutementModel.objects.by_organisme(organisme_id).values("pk")
    return (
        AuditLogModel.objects.by_organisme(organisme_id, recrutement_ids)
        .with_actor_names()
        .without_candidat_names()
    )
