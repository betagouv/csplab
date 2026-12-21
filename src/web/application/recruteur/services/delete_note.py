from uuid import UUID

from django.db import transaction
from django.utils import timezone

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


def delete_note(
    *,
    organisme_id: UUID,
    recrutement_id: UUID,
    candidature_id: UUID,
    note_id: UUID,
    utilisateur: UserModel,
) -> None:
    candidature_service = CandidatureAgentService(
        organisme_id=organisme_id,
        recrutement_id=recrutement_id,
        candidature_id=candidature_id,
        utilisateur=utilisateur,
    )
    candidature_service.check_accessible(PermissionAction.DELETE_NOTE)

    try:
        note = NoteModel.objects.by_candidature_author_and_id(
            candidature_id, utilisateur.username, note_id
        ).get()
    except NoteModel.DoesNotExist as error:
        raise NoteIntrouvable(note_id) from error

    with transaction.atomic():
        note.supprimee_le = timezone.now()
        note.save(update_fields=["supprimee_le", "updated_at"])
        log_action(
            actor_id=utilisateur.username,
            actor_type=ActorType.AGENT,
            object_type=ObjectType.CANDIDATURE,
            object_id=candidature_id,
            action=AuditAction.NOTE_DELETED,
            details={
                "type": AuditDetailType.NOTE,
                "id": note.id,
                "est_privee": note.est_privee,
            },
        )
