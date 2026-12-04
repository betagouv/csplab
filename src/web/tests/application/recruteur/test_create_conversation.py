from unittest.mock import Mock, patch

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError
from faker import Faker

from application.recruteur.services.create_conversation import create_conversation
from infrastructure.django_apps.candidate.models.document import DocumentModel
from infrastructure.django_apps.commons.enums import AuditAction
from infrastructure.django_apps.commons.models import AuditLogModel
from infrastructure.django_apps.messagerie.models import (
    ConversationModel,
    MessageModel,
)
from infrastructure.factories.candidate.candidature_django_factory import (
    create_recrutement_and_candidature_for_agent,
)
from tests.utils.message_documents import PDF_BYTES

fake = Faker("fr_FR")


def test_nothing_is_persisted_when_the_message_cannot_be_created(db):
    agent, organisme, recrutement, candidature = (
        create_recrutement_and_candidature_for_agent()
    )

    with pytest.raises(IntegrityError):
        create_conversation(
            organisme_id=organisme.id,
            recrutement_id=recrutement.pk,
            candidature_id=candidature.pk,
            objet=fake.sentence(nb_words=4),
            content="",
            documents=[],
            utilisateur=agent.utilisateur,
        )

    assert not ConversationModel.objects.exists()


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
        create_conversation(
            organisme_id=organisme.id,
            recrutement_id=recrutement.pk,
            candidature_id=candidature.pk,
            objet=fake.sentence(nb_words=4),
            content=fake.sentence(),
            documents=[],
            utilisateur=agent.utilisateur,
        )

    assert not ConversationModel.objects.exists()
    assert not MessageModel.objects.exists()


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
        create_conversation(
            organisme_id=organisme.id,
            recrutement_id=recrutement.pk,
            candidature_id=candidature.pk,
            objet=fake.sentence(nb_words=4),
            content=fake.sentence(),
            documents=[upload],
            utilisateur=agent.utilisateur,
        )

    assert not ConversationModel.objects.exists()
    assert not MessageModel.objects.exists()
    assert not DocumentModel.objects.exists()
    assert not AuditLogModel.objects.exists()


def test_created_conversation_is_read_for_its_author(db):
    agent, organisme, recrutement, candidature = (
        create_recrutement_and_candidature_for_agent()
    )

    conversation = create_conversation(
        organisme_id=organisme.id,
        recrutement_id=recrutement.pk,
        candidature_id=candidature.pk,
        objet=fake.sentence(nb_words=4),
        content=fake.sentence(),
        documents=[],
        utilisateur=agent.utilisateur,
    )

    assert conversation.is_unread is False
