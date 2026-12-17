from uuid import UUID

from django.db import transaction

from application.commons.services.log_action import log_action
from application.identite.context_services.permission_service import (
    PermissionService,
)
from application.recruteur.context_services.authorized_actions import (
    set_etape_actions_of_organisme,
)
from domain.commons.errors.organisme_errors import OrganismeNexistePas
from domain.identite.value_objects.permission_action import PermissionAction
from infrastructure.django_apps.commons.enums import ActorType, AuditAction, ObjectType
from infrastructure.django_apps.recruteur.models.organisme import OrganismeModel
from infrastructure.django_apps.users.models import UserModel


def initialize_organisme_etapes(
    *, organisme_id: UUID, utilisateur: UserModel
) -> OrganismeModel:
    PermissionService().authorize(
        action=PermissionAction.INITIALIZE_ORGANISME_STEPS,
        utilisateur=utilisateur,
        organisme_id=organisme_id,
    )
    with transaction.atomic():
        try:
            organisme = (
                OrganismeModel.objects.by_id(organisme_id)
                .select_for_update(no_key=True)
                .get()
            )
        except OrganismeModel.DoesNotExist as error:
            raise OrganismeNexistePas(str(organisme_id)) from error
        organisme.initialize_default_etapes()
        organisme.save(update_fields=["etapes", "updated_at"])
        log_action(
            actor_id=utilisateur.username,
            actor_type=ActorType.AGENT,
            object_type=ObjectType.ORGANISME,
            object_id=organisme.id,
            action=AuditAction.ORGANISME_ETAPES_INITIALIZED,
        )
    set_etape_actions_of_organisme(organisme, utilisateur=utilisateur)
    return organisme
