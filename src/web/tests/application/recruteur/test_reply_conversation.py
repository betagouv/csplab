from unittest.mock import Mock, patch

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError
from faker import Faker

from application.recruteur.services.reply_conversation import reply_conversation
from domain.candidate.exceptions.document_errors import FichierDeposeIncomplet
from domain.recruteur.errors.recrutement_errors import (
    ConversationInexistante,
)
from infrastructure.django_apps.candidate.models.document import DocumentModel
from infrastructure.django_apps.commons.enums import AuditAction
from infrastructure.django_apps.commons.models import AuditLogModel
from infrastructure.django_apps.messagerie.models import MessageModel
from infrastructure.factories.candidate.candidature_django_factory import (
    create_recrutement_and_candidature_for_agent,
)
from infrastructure.factories.messagerie.conversation_django_factory import (
    ConversationDjangoFactory,
)
from tests.utils.conversation_denials import (
    CONVERSATION_DENIALS,
    conversation_without_message,
)
from tests.utils.message_documents import PDF_BYTES

fake = Faker("fr_FR")


def test_nothing_is_persisted_when_the_message_cannot_be_created(db):
    agent, organisme, recrutement, candidature = (
        create_recrutement_and_candidature_for_agent()
    )
    conversation_id = ConversationDjangoFactory(candidature=candidature).pk

    with pytest.raises(IntegrityError):
        reply_conversation(
            organisme_id=organisme.id,
            recrutement_id=recrutement.pk,
            candidature_id=candidature.pk,
            conversation_id=conversation_id,
            content="",
            documents=[],
            utilisateur=agent.utilisateur,
        )

    assert not MessageModel.objects.exists()
    assert not AuditLogModel.objects.filter(action=AuditAction.MESSAGE_CREATED).exists()


def test_nothing_is_persisted_when_a_document_is_incomplete(db):
    agent, organisme, recrutement, candidature = (
        create_recrutement_and_candidature_for_agent()
    )
    incomplete = SimpleUploadedFile("cv.pdf", PDF_BYTES)
    incomplete.content_type = None

    with pytest.raises(FichierDeposeIncomplet):
        reply_conversation(
            organisme_id=organisme.id,
            recrutement_id=recrutement.pk,
            candidature_id=candidature.pk,
            conversation_id=ConversationDjangoFactory(candidature=candidature).pk,
            content=fake.sentence(nb_words=30),
            documents=[incomplete],
            utilisateur=agent.utilisateur,
        )

    assert not MessageModel.objects.exists()
    assert not DocumentModel.objects.exists()
    assert not AuditLogModel.objects.filter(action=AuditAction.MESSAGE_CREATED).exists()


def test_nothing_is_persisted_when_the_document_audit_log_fails(db):
    agent, organisme, recrutement, candidature = (
        create_recrutement_and_candidature_for_agent()
    )
    upload = SimpleUploadedFile("cv.pdf", PDF_BYTES, content_type="application/pdf")
    create = AuditLogModel.objects.create

    def fail_on_document(**kwargs):
        if kwargs["action"] == AuditAction.DOCUMENT_ADDED:
            raise RuntimeError("audit log write failed")
        return create(**kwargs)

    with (
        patch.object(AuditLogModel.objects, "create", new=fail_on_document),
        pytest.raises(RuntimeError),
    ):
        reply_conversation(
            organisme_id=organisme.id,
            recrutement_id=recrutement.pk,
            candidature_id=candidature.pk,
            conversation_id=ConversationDjangoFactory(candidature=candidature).pk,
            content=fake.sentence(nb_words=30),
            documents=[upload],
            utilisateur=agent.utilisateur,
        )

    assert not MessageModel.objects.exists()
    assert not DocumentModel.objects.exists()
    assert not AuditLogModel.objects.exists()


@patch.object(
    AuditLogModel,
    "save",
    new=Mock(side_effect=RuntimeError("audit log write failed")),
)
def test_nothing_is_persisted_when_the_audit_log_fails(db):
    agent, organisme, recrutement, candidature = (
        create_recrutement_and_candidature_for_agent()
    )

    with pytest.raises(RuntimeError):
        reply_conversation(
            organisme_id=organisme.id,
            recrutement_id=recrutement.pk,
            candidature_id=candidature.pk,
            conversation_id=ConversationDjangoFactory(candidature=candidature).pk,
            content=fake.sentence(nb_words=30),
            documents=[],
            utilisateur=agent.utilisateur,
        )

    assert not MessageModel.objects.exists()


@pytest.mark.parametrize("build_ids", CONVERSATION_DENIALS)
def test_conversation_not_of_the_candidature_is_not_found(db, build_ids):
    agent, organisme, recrutement, candidature = (
        create_recrutement_and_candidature_for_agent()
    )
    ids = build_ids(organisme, recrutement, candidature, conversation_without_message)

    with pytest.raises(ConversationInexistante):
        reply_conversation(
            organisme_id=ids.organisme_id,
            recrutement_id=ids.recrutement_id,
            candidature_id=ids.candidature_id,
            conversation_id=ids.conversation_id,
            content=fake.sentence(nb_words=30),
            documents=[],
            utilisateur=agent.utilisateur,
        )
