from uuid import UUID

from django.db import transaction

from application.commons.services.log_action import log_action
from application.identite.context_services.permission_service import (
    PermissionService,
)
from domain.identite.value_objects.permission_action import PermissionAction
from domain.recruteur.errors.tag_errors import TagNotFound
from infrastructure.django_apps.commons.enums import (
    ActorType,
    AuditAction,
    AuditDetailCause,
    AuditDetailType,
    AuditRelatedType,
    ObjectType,
)
from infrastructure.django_apps.tag.models import (
    CandidatureTagModel,
    NoteTagModel,
    RecrutementAgentTagModel,
    TagModel,
)
from infrastructure.django_apps.users.models import UserModel


def delete_tag(*, organisme_id: UUID, tag_id: UUID, utilisateur: UserModel) -> None:
    PermissionService().authorize(
        action=PermissionAction.DELETE_TAG,
        utilisateur=utilisateur,
        organisme_id=organisme_id,
    )

    with transaction.atomic():
        try:
            tag = TagModel.objects.by_id(organisme_id, tag_id).select_for_update().get()
        except TagModel.DoesNotExist as exc:
            raise TagNotFound(tag_id) from exc
        candidature_ids = list(
            CandidatureTagModel.objects.by_tag(tag_id).values_list(
                "candidature_id", flat=True
            )
        )
        notes = list(
            NoteTagModel.objects.on_active_notes()
            .by_tag(tag_id)
            .values_list("note_id", "note__candidature_id", "note__est_privee")
        )
        members = list(
            RecrutementAgentTagModel.objects.on_active_members()
            .by_tag(tag_id)
            .values_list(
                "recrutement_agent__recrutement_id", "recrutement_agent__agent_id"
            )
        )
        tag.delete()
        for candidature_id in candidature_ids:
            log_action(
                actor_id=utilisateur.username,
                actor_type=ActorType.AGENT,
                object_type=ObjectType.CANDIDATURE,
                object_id=candidature_id,
                action=AuditAction.CANDIDATURE_TAG_DETACHED,
                details={
                    "type": AuditDetailType.TAG,
                    "id": tag_id,
                    "name": tag.name,
                    "cause": AuditDetailCause.SUPPRESSION,
                },
            )
        for note_id, candidature_id, est_privee in notes:
            log_action(
                actor_id=utilisateur.username,
                actor_type=ActorType.AGENT,
                object_type=ObjectType.CANDIDATURE,
                object_id=candidature_id,
                action=AuditAction.NOTE_TAG_DETACHED,
                details={
                    "type": AuditDetailType.TAG,
                    "id": tag_id,
                    "name": tag.name,
                    "related_type": AuditRelatedType.NOTE,
                    "related_id": note_id,
                    "cause": AuditDetailCause.SUPPRESSION,
                    "is_private": est_privee,
                },
            )
        for recrutement_id, agent_id in members:
            log_action(
                actor_id=utilisateur.username,
                actor_type=ActorType.AGENT,
                object_type=ObjectType.RECRUTEMENT,
                object_id=recrutement_id,
                action=AuditAction.RECRUTEMENT_AGENT_TAG_DETACHED,
                details={
                    "type": AuditDetailType.TAG,
                    "id": tag_id,
                    "name": tag.name,
                    "related_type": AuditRelatedType.AGENT,
                    "related_id": agent_id,
                    "cause": AuditDetailCause.SUPPRESSION,
                },
            )
        log_action(
            actor_id=utilisateur.username,
            actor_type=ActorType.AGENT,
            object_type=ObjectType.ORGANISME,
            object_id=organisme_id,
            action=AuditAction.TAG_DELETED,
            details={"type": AuditDetailType.TAG, "id": tag_id, "name": tag.name},
        )
