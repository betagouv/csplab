from uuid import UUID

from django.db import transaction

from application.commons.services.log_action import log_action
from application.recruteur.context_services.candidature_agent_service import (
    CandidatureAgentService,
)
from domain.identite.value_objects.permission_action import PermissionAction
from domain.recruteur.errors.note_errors import NoteIntrouvable
from infrastructure.django_apps.commons.enums import (
    ActorType,
    AuditAction,
    AuditDetailType,
    ObjectType,
)
from infrastructure.django_apps.recruteur.models.note import NoteModel
from infrastructure.django_apps.users.models import UserModel


def update_note(
    *,
    organisme_id: UUID,
    recrutement_id: UUID,
    candidature_id: UUID,
    note_id: UUID,
    message: str,
    utilisateur: UserModel,
    est_privee: bool | None = None,
) -> NoteModel:
    candidature_service = CandidatureAgentService(
        organisme_id=organisme_id,
        recrutement_id=recrutement_id,
        candidature_id=candidature_id,
        utilisateur=utilisateur,
    )
    candidature_service.check_accessible(PermissionAction.UPDATE_NOTE)

    with transaction.atomic():
        try:
            note = (
                NoteModel.objects.by_candidature_author_and_id(
                    candidature_id, utilisateur.username, note_id
                )
                .with_tags()
                .select_for_update(of=("self",))
                .get()
            )
        except NoteModel.DoesNotExist as error:
            raise NoteIntrouvable(note_id) from error

        was_private = note.est_privee
        note.message = message
        if est_privee is not None:
            note.est_privee = est_privee
        note.save(update_fields=["message", "est_privee", "updated_at"])
        if note.est_privee == was_private:
            action = AuditAction.NOTE_EDITED
        elif note.est_privee:
            action = AuditAction.NOTE_UNSHARED
        else:
            action = AuditAction.NOTE_SHARED
        log_action(
            actor_id=utilisateur.username,
            actor_type=ActorType.AGENT,
            object_type=ObjectType.CANDIDATURE,
            object_id=candidature_id,
            action=action,
            details={
                "type": AuditDetailType.NOTE,
                "id": note.id,
                "is_private": note.est_privee,
            },
        )
    return note
