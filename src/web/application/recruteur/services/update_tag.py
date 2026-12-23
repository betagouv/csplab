from uuid import UUID

from django.db import IntegrityError, transaction

from application.commons.services.log_action import AuditLogDetails, log_action
from application.identite.context_services.permission_service import (
    PermissionService,
)
from domain.identite.value_objects.permission_action import PermissionAction
from domain.recruteur.errors.tag_errors import TagAlreadyExists, TagNotFound
from infrastructure.django_apps.commons.enums import (
    ActorType,
    AuditAction,
    AuditDetailType,
    ObjectType,
)
from infrastructure.django_apps.tag.models import TagColor, TagModel
from infrastructure.django_apps.users.models import UserModel


def update_tag(
    *,
    organisme_id: UUID,
    tag_id: UUID,
    utilisateur: UserModel,
    name: str,
    color: TagColor,
) -> TagModel:
    PermissionService().authorize(
        action=PermissionAction.UPDATE_TAG,
        utilisateur=utilisateur,
        organisme_id=organisme_id,
    )

    with transaction.atomic():
        try:
            # TODO : la course lecture/écriture concurrente n'est pas testée
            # (pas critique pour les étiquettes, revue #2036)
            tag = TagModel.objects.by_id(organisme_id, tag_id).select_for_update().get()
        except TagModel.DoesNotExist as exc:
            raise TagNotFound(tag_id) from exc

        ancien_nom = tag.name
        ancienne_couleur = tag.color
        tag.name = name
        tag.color = color
        try:
            tag.save(update_fields=["updated_at", "name", "color"])
        except IntegrityError as exc:
            raise TagAlreadyExists(tag.name) from exc
        details: AuditLogDetails = {
            "type": AuditDetailType.TAG,
            "id": tag.id,
            "name": tag.name,
            "color": tag.color,
        }
        if ancien_nom != tag.name:
            details["old_name"] = ancien_nom
        if ancienne_couleur != tag.color:
            details["old_color"] = ancienne_couleur
        log_action(
            actor_id=utilisateur.username,
            actor_type=ActorType.AGENT,
            object_type=ObjectType.ORGANISME,
            object_id=organisme_id,
            action=AuditAction.TAG_UPDATED,
            details=details,
        )
    return tag
