from typing import NamedTuple
from uuid import UUID, uuid4

import pytest

from infrastructure.factories.candidate.candidature_django_factory import (
    CandidatureDjangoFactory,
    create_recrutement_with_candidature,
)
from infrastructure.factories.identite.organisme_django_factory import (
    OrganismeDjangoFactory,
)
from infrastructure.factories.messagerie.conversation_django_factory import (
    ConversationDjangoFactory,
)
from infrastructure.factories.recruteur.recrutement_django_factory import (
    RecrutementDjangoFactory,
)


class ConversationIds(NamedTuple):
    organisme_id: UUID
    recrutement_id: UUID
    candidature_id: UUID
    conversation_id: UUID | None


def conversation_without_message(candidature):
    return ConversationDjangoFactory(candidature=candidature).pk


def _conversation(conversation_of, candidature):
    return conversation_of(candidature) if conversation_of else None


def _unknown_organisme(organisme, recrutement, candidature, conversation_of=None):
    return ConversationIds(
        uuid4(),
        recrutement.pk,
        candidature.pk,
        _conversation(conversation_of, candidature),
    )


def _unknown_recrutement(organisme, recrutement, candidature, conversation_of=None):
    return ConversationIds(
        organisme.id,
        uuid4(),
        candidature.pk,
        _conversation(conversation_of, candidature),
    )


def _recrutement_from_another_organisme(
    organisme, recrutement, candidature, conversation_of=None
):
    autre_recrutement = RecrutementDjangoFactory(organisme=OrganismeDjangoFactory())
    return ConversationIds(
        organisme.id,
        autre_recrutement.pk,
        candidature.pk,
        _conversation(conversation_of, candidature),
    )


def _candidature_from_another_recrutement(
    organisme, recrutement, candidature, conversation_of=None
):
    _, autre_candidature = create_recrutement_with_candidature(organisme)
    return ConversationIds(
        organisme.id,
        recrutement.pk,
        autre_candidature.pk,
        _conversation(conversation_of, autre_candidature),
    )


def _unknown_candidature(organisme, recrutement, candidature, conversation_of=None):
    return ConversationIds(
        organisme.id,
        recrutement.pk,
        uuid4(),
        _conversation(conversation_of, candidature),
    )


def _unknown_conversation(organisme, recrutement, candidature, conversation_of):
    return ConversationIds(organisme.id, recrutement.pk, candidature.pk, uuid4())


def _conversation_from_another_candidature(
    organisme, recrutement, candidature, conversation_of
):
    autre_candidature = CandidatureDjangoFactory(etape=candidature.etape)
    return ConversationIds(
        organisme.id,
        recrutement.pk,
        candidature.pk,
        conversation_of(autre_candidature),
    )


CANDIDATURE_DENIALS = [
    pytest.param(_unknown_organisme, id="unknown_organisme"),
    pytest.param(_unknown_recrutement, id="unknown_recrutement"),
    pytest.param(
        _recrutement_from_another_organisme, id="recrutement_from_another_organisme"
    ),
    pytest.param(
        _candidature_from_another_recrutement, id="candidature_from_another_recrutement"
    ),
    pytest.param(_unknown_candidature, id="unknown_candidature"),
]
CONVERSATION_DENIALS = [
    pytest.param(_unknown_conversation, id="unknown_conversation"),
    pytest.param(
        _conversation_from_another_candidature,
        id="conversation_from_another_candidature",
    ),
]
