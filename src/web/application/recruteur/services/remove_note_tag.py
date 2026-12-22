from uuid import UUID

from django.db import transaction

from application.commons.services.log_action import log_action
from application.recruteur.context_services.candidature_agent_service import (
    CandidatureAgentService,
)
from domain.identite.value_objects.permission_action import PermissionAction
from domain.recruteur.errors.note_errors import NoteIntrouvable
from domain.recruteur.errors.tag_errors import TagNotOnNote
from infrastructure.django_apps.commons.enums import (
    ActorType,
    AuditAction,
    AuditDetailType,
    AuditRelatedType,
    ObjectType,
)
from infrastructure.django_apps.recruteur.models.note import NoteModel
from infrastructure.django_apps.tag.models import NoteTagModel, TagModel
from infrastructure.django_apps.users.models import UserModel


def remove_note_tag(
    *,
    organisme_id: UUID,
    recrutement_id: UUID,
    candidature_id: UUID,
    note_id: UUID,
    tag_id: UUID,
    utilisateur: UserModel,
) -> None:
    candidature_service = CandidatureAgentService(
        organisme_id=organisme_id,
        recrutement_id=recrutement_id,
        candidature_id=candidature_id,
        utilisateur=utilisateur,
    )
    candidature_service.check_accessible(PermissionAction.UPDATE_NOTE)

    with transaction.atomic():
        est_privee = (
            NoteModel.objects.by_candidature_author_and_id(
                candidature_id, utilisateur.username, note_id
            )
            .select_for_update()
            .values_list("est_privee", flat=True)
            .first()
        )
        if est_privee is None:
            raise NoteIntrouvable(note_id)

        deleted, _ = NoteTagModel.objects.by_note_and_tag(note_id, tag_id).delete()
        if deleted == 0:
            raise TagNotOnNote(tag_id)
        log_action(
            actor_id=utilisateur.username,
            actor_type=ActorType.AGENT,
            object_type=ObjectType.CANDIDATURE,
            object_id=candidature_id,
            action=AuditAction.NOTE_TAG_DETACHED,
            details={
                "type": AuditDetailType.TAG,
                "id": tag_id,
                "related_type": AuditRelatedType.NOTE,
                "related_id": note_id,
                "name": TagModel.objects.by_id(organisme_id, tag_id)
                .values_list("name", flat=True)
                .first(),
                "is_private": est_privee,
            },
        )
