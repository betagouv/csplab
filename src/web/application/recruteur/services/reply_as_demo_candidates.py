import os
from datetime import timedelta
from uuid import uuid4

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from application.commons.services.log_action import log_action
from infrastructure.django_apps.commons.enums import (
    ActorType,
    AuditAction,
    AuditDetailType,
    AuditRelatedType,
    ObjectType,
)
from infrastructure.django_apps.messagerie.models import (
    ConversationModel,
    MessageModel,
)

DEMO_CANDIDATE_REPLY = (
    "Je suis un candidat fictif. Je réponds à votre message pour que vous "
    "puissiez avoir une expérience complète de l'activité messagerie."
)


def reply_as_demo_candidates() -> int:
    if os.environ.get("SCALEWAY_ENV") == "prod":
        return 0
    delay = timedelta(minutes=settings.DEMO_AUTO_REPLY_DELAY_MINUTES)
    conversations = (
        ConversationModel.objects.of_demo_candidates().awaiting_candidate_reply(
            timezone.now() - delay
        )
    )

    replies = 0
    for conversation in conversations:
        with transaction.atomic():
            message = MessageModel.objects.create(
                id=uuid4(),
                conversation_id=conversation.pk,
                auteur_id=conversation.candidat_id,
                contenu=DEMO_CANDIDATE_REPLY,
            )
            log_action(
                actor_id=conversation.candidat_id,
                actor_type=ActorType.CANDIDAT,
                object_type=ObjectType.CANDIDATURE,
                object_id=conversation.candidature_id,
                action=AuditAction.MESSAGE_CREATED,
                details={
                    "type": AuditDetailType.MESSAGE,
                    "id": message.id,
                    "related_type": AuditRelatedType.CONVERSATION,
                    "related_id": conversation.pk,
                },
            )
        replies += 1
    return replies
