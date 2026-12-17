from uuid import UUID

from django.db import transaction

from application.commons.services.log_action import log_action
from application.recruteur.context_services.candidature_agent_service import (
    CandidatureAgentService,
)
from domain.identite.value_objects.permission_action import PermissionAction
from domain.recruteur.errors.tag_errors import TagNotOnCandidature
from infrastructure.django_apps.commons.enums import (
    ActorType,
    AuditAction,
    AuditDetailType,
    ObjectType,
)
from infrastructure.django_apps.tag.models import CandidatureTagModel, TagModel
from infrastructure.django_apps.users.models import UserModel


def remove_candidature_tag(
    *,
    organisme_id: UUID,
    recrutement_id: UUID,
    candidature_id: UUID,
    tag_id: UUID,
    utilisateur: UserModel,
) -> None:
    candidature_service = CandidatureAgentService(
        organisme_id=organisme_id,
        recrutement_id=recrutement_id,
        candidature_id=candidature_id,
        utilisateur=utilisateur,
    )
    candidature_service.check_accessible(
        PermissionAction.MANAGE_TAG_ON_APPLICATION, check_candidature=False
    )

    with transaction.atomic():
        candidature_service.lock_candidature()

        deleted, _ = CandidatureTagModel.objects.by_candidature_and_tag(
            candidature_id, tag_id
        ).delete()
        if deleted == 0:
            raise TagNotOnCandidature(tag_id)
        log_action(
            actor_id=utilisateur.username,
            actor_type=ActorType.AGENT,
            object_type=ObjectType.CANDIDATURE,
            object_id=candidature_id,
            action=AuditAction.CANDIDATURE_TAG_DETACHED,
            details={
                "type": AuditDetailType.TAG,
                "id": tag_id,
                "name": TagModel.objects.by_id(organisme_id, tag_id)
                .values_list("name", flat=True)
                .first(),
            },
        )
