from uuid import UUID

from django.db import transaction

from application.commons.services.log_action import log_action
from application.identite.context_services.permission_service import (
    PermissionService,
)
from application.recruteur.context_services.recrutement_agent_service import (
    RecrutementAgentService,
)
from domain.identite.value_objects.permission_action import PermissionAction
from domain.recruteur.errors.tag_errors import TagNotFound
from infrastructure.django_apps.commons.enums import (
    ActorType,
    AuditAction,
    AuditDetailType,
    AuditRelatedType,
    ObjectType,
)
from infrastructure.django_apps.tag.models import RecrutementAgentTagModel, TagModel
from infrastructure.django_apps.users.models import UserModel


def add_recrutement_agent_tag(
    *,
    organisme_id: UUID,
    recrutement_id: UUID,
    agent_id: UUID,
    tag_id: UUID,
    utilisateur: UserModel,
) -> None:
    PermissionService().authorize(
        action=PermissionAction.MANAGE_TAG_ON_MEMBER,
        utilisateur=utilisateur,
        organisme_id=organisme_id,
        recrutement_id=recrutement_id,
    )
    contexte = RecrutementAgentService(
        organisme_id=organisme_id, recrutement_id=recrutement_id
    )
    contexte.check_recrutement_belongs_to_organisme()

    with transaction.atomic():
        membre = contexte.get_active_member(agent_id, for_update=True)
        try:
            tag = TagModel.objects.by_id(organisme_id, tag_id).select_for_update().get()
        except TagModel.DoesNotExist as error:
            raise TagNotFound(tag_id) from error

        RecrutementAgentTagModel.objects.poser(recrutement_agent=membre, tag=tag)
        log_action(
            actor_id=utilisateur.username,
            actor_type=ActorType.AGENT,
            object_type=ObjectType.RECRUTEMENT,
            object_id=recrutement_id,
            action=AuditAction.RECRUTEMENT_AGENT_TAG_ATTACHED,
            details={
                "type": AuditDetailType.TAG,
                "id": tag.id,
                "name": tag.name,
                "related_type": AuditRelatedType.AGENT,
                "related_id": agent_id,
            },
        )
