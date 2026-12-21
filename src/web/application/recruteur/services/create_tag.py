from uuid import UUID, uuid4

from django.db import IntegrityError, transaction

from application.commons.services.log_action import log_action
from application.identite.context_services.permission_service import (
    PermissionService,
)
from domain.identite.value_objects.permission_action import PermissionAction
from domain.recruteur.errors.tag_errors import TagAlreadyExists
from infrastructure.django_apps.commons.enums import (
    ActorType,
    AuditAction,
    AuditDetailType,
    ObjectType,
)
from infrastructure.django_apps.tag.models import TagCategory, TagColor, TagModel
from infrastructure.django_apps.users.models import UserModel


def create_tag(
    *,
    organisme_id: UUID,
    utilisateur: UserModel,
    name: str,
    category: TagCategory,
    color: TagColor = TagColor.BLEU,
) -> TagModel:
    PermissionService().authorize(
        action=PermissionAction.CREATE_TAG,
        utilisateur=utilisateur,
        organisme_id=organisme_id,
    )

    with transaction.atomic():
        try:
            tag = TagModel.objects.create(
                id=uuid4(),
                organisme_id=organisme_id,
                name=name,
                category=category,
                color=color,
            )
        except IntegrityError as exc:
            raise TagAlreadyExists(name) from exc
        log_action(
            actor_id=utilisateur.username,
            actor_type=ActorType.AGENT,
            object_type=ObjectType.ORGANISME,
            object_id=organisme_id,
            action=AuditAction.TAG_CREATED,
            details={
                "type": AuditDetailType.TAG,
                "id": tag.id,
                "name": tag.name,
                "category": category,
            },
        )
    return tag
