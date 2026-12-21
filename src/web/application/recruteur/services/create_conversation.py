from uuid import UUID, uuid4

from django.core.files.uploadedfile import UploadedFile
from django.db import transaction

from application.commons.services.log_action import log_action
from application.recruteur.context_services.candidature_agent_service import (
    CandidatureAgentService,
)
from domain.identite.value_objects.permission_action import PermissionAction
from infrastructure.django_apps.candidate.models.document import DocumentModel
from infrastructure.django_apps.commons.enums import (
    ActorType,
    AuditAction,
    AuditDetailType,
    AuditRelatedType,
    ObjectType,
)
from infrastructure.django_apps.messagerie.models import (
    ConversationModel,
    MessageDocumentModel,
    MessageModel,
)
from infrastructure.django_apps.users.models import UserModel


def create_conversation(
    *,
    organisme_id: UUID,
    recrutement_id: UUID,
    candidature_id: UUID,
    objet: str,
    content: str,
    documents: list[UploadedFile],
    utilisateur: UserModel,
) -> ConversationModel:
    candidature_service = CandidatureAgentService(
        organisme_id=organisme_id,
        recrutement_id=recrutement_id,
        candidature_id=candidature_id,
        utilisateur=utilisateur,
    )
    candidature_service.check_accessible(PermissionAction.CREATE_CONVERSATION)

    auteur_id = utilisateur.username

    with transaction.atomic():
        conversation = ConversationModel.objects.create(
            id=uuid4(), candidature_id=candidature_id, objet=objet
        )
        message = MessageModel.objects.create(
            id=uuid4(),
            conversation=conversation,
            auteur_id=auteur_id,
            contenu=content,
        )
        attachements = DocumentModel.objects.bulk_create(
            DocumentModel.objects.build_from_upload(
                upload, candidature_id=candidature_id, depose_par_id=auteur_id
            )
            for upload in documents
        )
        MessageDocumentModel.objects.bulk_create(
            MessageDocumentModel(id=uuid4(), message=message, document=document)
            for document in attachements
        )
        log_action(
            actor_id=auteur_id,
            actor_type=ActorType.AGENT,
            object_type=ObjectType.CANDIDATURE,
            object_id=candidature_id,
            action=AuditAction.CONVERSATION_CREATED,
            details={"type": AuditDetailType.CONVERSATION, "id": conversation.id},
        )
        log_action(
            actor_id=auteur_id,
            actor_type=ActorType.AGENT,
            object_type=ObjectType.CANDIDATURE,
            object_id=candidature_id,
            action=AuditAction.MESSAGE_CREATED,
            details={
                "type": AuditDetailType.MESSAGE,
                "id": message.id,
                "related_type": AuditRelatedType.CONVERSATION,
                "related_id": conversation.id,
            },
        )
        for document in attachements:
            log_action(
                actor_id=auteur_id,
                actor_type=ActorType.AGENT,
                object_type=ObjectType.CANDIDATURE,
                object_id=candidature_id,
                action=AuditAction.DOCUMENT_ADDED,
                details={
                    "type": AuditDetailType.DOCUMENT,
                    "id": document.id,
                    "related_type": AuditRelatedType.MESSAGE,
                    "related_id": message.id,
                },
            )

    return (
        ConversationModel.objects.by_candidature(candidature_id)
        .with_message_summary()
        .with_is_unread(auteur_id)
        .get(pk=conversation.id)
    )
