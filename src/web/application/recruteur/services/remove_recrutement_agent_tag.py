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
from domain.recruteur.errors.tag_errors import TagNotOnMember
from infrastructure.django_apps.commons.enums import (
    ActorType,
    AuditAction,
    AuditDetailType,
    AuditRelatedType,
    ObjectType,
)
from infrastructure.django_apps.tag.models import RecrutementAgentTagModel, TagModel
from infrastructure.django_apps.users.models import UserModel


def remove_recrutement_agent_tag(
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
        deleted, _ = RecrutementAgentTagModel.objects.by_agent_and_tag(
            membre.pk, tag_id
        ).delete()
        if deleted == 0:
            raise TagNotOnMember(tag_id)
        log_action(
            actor_id=utilisateur.username,
            actor_type=ActorType.AGENT,
            object_type=ObjectType.RECRUTEMENT,
            object_id=recrutement_id,
            action=AuditAction.RECRUTEMENT_AGENT_TAG_DETACHED,
            details={
                "type": AuditDetailType.TAG,
                "id": tag_id,
                "related_type": AuditRelatedType.AGENT,
                "related_id": agent_id,
                "name": TagModel.objects.by_id(organisme_id, tag_id)
                .values_list("name", flat=True)
                .first(),
            },
        )
