from unittest.mock import patch
from uuid import uuid4

import pytest
from django.conf import settings
from django.urls import reverse
from rest_framework import status

from domain.candidate.exceptions.document_errors import FichierDeposeIncomplet
from domain.recruteur.value_objects.roles import AgentOrganismeRole
from infrastructure.django_apps.candidate.enums.type_document import TypeDocument
from infrastructure.django_apps.candidate.models.document import DocumentQuerySet
from infrastructure.django_apps.commons.enums import ActorType, AuditAction, ObjectType
from infrastructure.django_apps.commons.models import AuditLogModel
from infrastructure.django_apps.messagerie.models import (
    ConversationModel,
    ConversationQuerySet,
    MessageDocumentModel,
    MessageModel,
)
from infrastructure.factories.candidate.candidature_django_factory import (
    create_recrutement_with_candidature,
)
from infrastructure.factories.identite.organisme_django_factory import (
    OrganismeDjangoFactory,
    create_organisme_with_agent,
)
from infrastructure.factories.messagerie.conversation_django_factory import (
    ConversationDjangoFactory,
    ConversationLectureDjangoFactory,
    MessageDjangoFactory,
)
from infrastructure.factories.recruteur.recrutement_django_factory import (
    RecrutementDjangoFactory,
)
from presentation.recruteur.views.candidature_conversations import (
    ConversationPagination,
)
from tests.utils.conversation_views import AUTHORIZED_ROLES, HTTP_METHODS, grant
from tests.utils.message_documents import INVALID_DOCUMENTS, valid_documents

TAILLE_PAGE_LIMITEE = 1
TAILLE_PAGE_PAR_DEFAUT = 20
NB_CONVERSATIONS = 2
NB_CONVERSATIONS_N_PLUS_UN = 5
NOMBRE_REQUETES_LISTE_ATTENDU = (
    2  # authentication (view + RateLimitHeadersMiddleware)
    + 1  # organisme exists
    + 1  # agent's organisme role
    + 1  # recrutement belongs to organisme
    + 1  # candidature belongs to recrutement
    + 2  # pagination: count + page
    + 2  # prefetch premiers_messages + derniers_messages (auteur via select_related)
)


def _url(organisme_uuid, recrutement_uuid, candidature_uuid):
    return reverse(
        "recruteur:organisme_recrutement_candidature_conversations",
        kwargs={
            "organisme_uuid": organisme_uuid,
            "recrutement_uuid": recrutement_uuid,
            "candidature_uuid": candidature_uuid,
        },
    )


def _conversation_with_messages(candidature, *contenus):
    conversation = ConversationDjangoFactory(candidature=candidature)
    for contenu in contenus:
        MessageDjangoFactory(conversation=conversation, contenu=contenu)
    return conversation


def _unknown_organisme(organisme, recrutement, candidature):
    return uuid4(), recrutement.pk, candidature.pk


def _unknown_recrutement(organisme, recrutement, candidature):
    return organisme.id, uuid4(), candidature.pk


def _recrutement_from_another_organisme(organisme, recrutement, candidature):
    autre_recrutement = RecrutementDjangoFactory(organisme=OrganismeDjangoFactory())
    return organisme.id, autre_recrutement.pk, candidature.pk


def _candidature_from_another_recrutement(organisme, recrutement, candidature):
    _, autre_candidature = create_recrutement_with_candidature(organisme)
    return organisme.id, recrutement.pk, autre_candidature.pk


def _unknown_candidature(organisme, recrutement, candidature):
    return organisme.id, recrutement.pk, uuid4()


def _payload(**overrides):
    return {"objet": "Convocation", "content": "Bonjour", **overrides}


UNKNOWN_OR_FOREIGN_IDS = pytest.mark.parametrize(
    "build_ids",
    [
        _unknown_organisme,
        _unknown_recrutement,
        _recrutement_from_another_organisme,
        _candidature_from_another_recrutement,
        _unknown_candidature,
    ],
    ids=[
        "unknown_organisme",
        "unknown_recrutement",
        "recrutement_from_another_organisme",
        "candidature_from_another_recrutement",
        "unknown_candidature",
    ],
)


def _call(client, method, url, **payload):
    if method == "post":
        return client.post(url, _payload(**payload), format="multipart")
    return client.get(url)


@pytest.fixture
def contexte(test_user):
    agent, organisme, recrutement, candidature = grant(
        test_user, AgentOrganismeRole.SUPERVISEUR, None
    )
    return agent, candidature, _url(organisme.id, recrutement.pk, candidature.pk)


class TestAccess:
    @HTTP_METHODS
    def test_anonymous_access_is_unauthorized(self, api_client, method):
        response = _call(api_client, method, _url(uuid4(), uuid4(), uuid4()))

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    @HTTP_METHODS
    @pytest.mark.parametrize(
        "role", [AgentOrganismeRole.AGENT, None], ids=["no_recrutement_role", "no_role"]
    )
    def test_is_forbidden_for(self, authenticated_client, test_user, method, role):
        if role is None:
            organisme = OrganismeDjangoFactory()
        else:
            _, organisme = create_organisme_with_agent(role=role, utilisateur=test_user)
        recrutement, candidature = create_recrutement_with_candidature(organisme)

        response = _call(
            authenticated_client,
            method,
            _url(organisme.id, recrutement.pk, candidature.pk),
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == {"error": "Cette candidature n'est pas accessible."}

    @HTTP_METHODS
    @UNKNOWN_OR_FOREIGN_IDS
    def test_returns_404_for(self, authenticated_client, test_user, method, build_ids):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR, utilisateur=test_user
        )
        recrutement, candidature = create_recrutement_with_candidature(organisme)

        response = _call(
            authenticated_client,
            method,
            _url(*build_ids(organisme, recrutement, candidature)),
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == {"error": "Cette candidature n'est pas accessible."}

    @pytest.mark.parametrize(
        "method,queryset_method",
        [("get", "by_candidature"), ("post", "create")],
    )
    def test_unexpected_error_is_a_server_error(
        self, authenticated_client, contexte, method, queryset_method
    ):
        *_, url = contexte

        with patch.object(
            ConversationQuerySet, queryset_method, side_effect=RuntimeError("boom")
        ):
            response = _call(authenticated_client, method, url)

        assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
        assert response.json() == {"error": "Unexpected error"}


class TestListConversations:
    @AUTHORIZED_ROLES
    def test_authorized_agent_lists_conversations(
        self, authenticated_client, test_user, organisme_role, recrutement_role
    ):
        _, organisme, recrutement, candidature = grant(
            test_user, organisme_role, recrutement_role
        )
        _conversation_with_messages(candidature, "Bonjour")
        _conversation_with_messages(candidature, "Merci", "x" * 1000)

        response = authenticated_client.get(
            _url(organisme.id, recrutement.pk, candidature.pk)
        )

        assert response.status_code == status.HTTP_200_OK
        assert not response.has_header("ETag")
        assert set(response["Cache-Control"].split(", ")) == {"private", "no-store"}
        body = response.json()
        assert body["count"] == NB_CONVERSATIONS
        results = body["results"]
        assert set(results[0].keys()) == {
            "uuid",
            "objet",
            "creator",
            "created_at",
            "last_message_content",
            "last_message_author",
            "last_message_created_at",
            "is_unread",
        }
        assert all(result["is_unread"] is True for result in results)
        dates = [result["last_message_created_at"] for result in results]
        assert dates == sorted(dates, reverse=True)
        assert all(
            len(result["last_message_content"])
            <= settings.CONVERSATION_LAST_MESSAGE_CONTENT_MAX_LENGTH
            for result in results
        )

    def test_is_unread_depends_on_the_read_receipt_of_the_current_user(
        self, authenticated_client, contexte
    ):
        agent, candidature, url = contexte
        read = _conversation_with_messages(candidature, "Read")
        read_by_another_user = _conversation_with_messages(candidature, "Other")
        unread = _conversation_with_messages(candidature, "Unread")
        replied_after_read = _conversation_with_messages(candidature, "Replied")
        ConversationLectureDjangoFactory(
            conversation=read, utilisateur=agent.utilisateur
        )
        ConversationLectureDjangoFactory(conversation=read_by_another_user)
        ConversationLectureDjangoFactory(
            conversation=replied_after_read, utilisateur=agent.utilisateur
        )
        MessageDjangoFactory(conversation=replied_after_read)

        response = authenticated_client.get(url)

        assert response.status_code == status.HTTP_200_OK
        is_unread = {r["uuid"]: r["is_unread"] for r in response.json()["results"]}
        assert is_unread == {
            str(read.pk): False,
            str(read_by_another_user.pk): True,
            str(unread.pk): True,
            str(replied_after_read.pk): True,
        }

    def test_conversation_last_written_by_the_agent_is_not_unread(
        self, authenticated_client, contexte
    ):
        agent, candidature, url = contexte
        conversation = ConversationDjangoFactory(candidature=candidature)
        MessageDjangoFactory(conversation=conversation)
        MessageDjangoFactory(conversation=conversation, auteur=agent.utilisateur)

        response = authenticated_client.get(url)

        (result,) = response.json()["results"]
        assert result["is_unread"] is False

    def test_does_not_trigger_n_plus_one_queries(
        self, authenticated_client, contexte, django_assert_num_queries
    ):
        _, candidature, url = contexte
        for _ in range(NB_CONVERSATIONS_N_PLUS_UN):
            _conversation_with_messages(candidature, "Bonjour", "Merci")

        with django_assert_num_queries(NOMBRE_REQUETES_LISTE_ATTENDU):
            response = authenticated_client.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert response.json()["count"] == NB_CONVERSATIONS_N_PLUS_UN

    def test_limit_param_caps_page_size(self, authenticated_client, contexte):
        _, candidature, url = contexte
        for _ in range(TAILLE_PAGE_LIMITEE + 1):
            _conversation_with_messages(candidature, "Bonjour")

        response = authenticated_client.get(url, {"limit": TAILLE_PAGE_LIMITEE})

        assert response.status_code == status.HTTP_200_OK
        body = response.json()
        assert len(body["results"]) == TAILLE_PAGE_LIMITEE
        assert body["next"] is not None

    def test_default_page_size_is_20(self):
        assert ConversationPagination.page_size == TAILLE_PAGE_PAR_DEFAUT

    def test_lists_only_the_conversations_of_the_candidature(
        self, authenticated_client, contexte
    ):
        _, candidature, url = contexte
        _, autre_candidature = create_recrutement_with_candidature(
            candidature.etape.recrutement.organisme
        )
        conversation = _conversation_with_messages(candidature, "Bonjour")
        _conversation_with_messages(autre_candidature, "Bonjour")

        response = authenticated_client.get(url)

        assert [r["uuid"] for r in response.json()["results"]] == [str(conversation.pk)]

    def test_exposes_first_and_last_message_authors(
        self, authenticated_client, contexte
    ):
        _, candidature, url = contexte
        conversation = ConversationDjangoFactory(candidature=candidature)
        premier = MessageDjangoFactory(conversation=conversation, contenu="Premier")
        dernier = MessageDjangoFactory(conversation=conversation, contenu="Dernier")

        response = authenticated_client.get(url)

        (result,) = response.json()["results"]
        assert result["creator"] == premier.auteur.get_full_name()
        assert result["last_message_author"] == dernier.auteur.get_full_name()
        assert result["last_message_content"] == "Dernier"


class TestCreateConversation:
    @AUTHORIZED_ROLES
    def test_authorized_agent_creates_a_conversation(
        self, authenticated_client, test_user, organisme_role, recrutement_role
    ):
        agent, organisme, recrutement, candidature = grant(
            test_user, organisme_role, recrutement_role
        )

        response = _call(
            authenticated_client,
            "post",
            _url(organisme.id, recrutement.pk, candidature.pk),
        )

        assert response.status_code == status.HTTP_201_CREATED
        body = response.json()
        assert body["objet"] == "Convocation"
        assert body["last_message_content"] == "Bonjour"
        assert body["creator"] == body["last_message_author"]
        assert body["is_unread"] is False
        message = MessageModel.objects.get(conversation_id=body["uuid"])
        assert message.auteur_id == agent.utilisateur_id
        assert not AuditLogModel.objects.filter(
            action=AuditAction.DOCUMENT_ADDED
        ).exists()
        assert (
            AuditLogModel.objects.filter(action=AuditAction.MESSAGE_CREATED).count()
            == 1
        )

    def test_created_conversation_is_persisted_audited_and_listed(
        self, authenticated_client, contexte
    ):
        agent, candidature, url = contexte

        response = _call(authenticated_client, "post", url, documents=valid_documents())

        assert response.status_code == status.HTTP_201_CREATED
        created = response.json()
        conversation = ConversationModel.objects.get(pk=created["uuid"])
        assert conversation.candidature_id == candidature.pk
        assert conversation.objet == "Convocation"
        audit = AuditLogModel.objects.get(details__id=str(conversation.pk))
        assert audit.object_type == ObjectType.CANDIDATURE
        assert audit.object_id == candidature.pk
        assert audit.action == AuditAction.CONVERSATION_CREATED
        assert audit.actor_id == agent.utilisateur_id
        assert audit.actor_type == ActorType.AGENT
        pieces_jointes = MessageDocumentModel.objects.select_related("document").filter(
            message__conversation_id=conversation.pk
        )
        documents = [piece.document for piece in pieces_jointes]
        assert sorted(d.nom_original for d in documents) == [
            "cv.pdf",
            "diplome.pdf",
            "lettre.pdf",
            "photo.png",
            "scan.jpg",
        ]
        assert all(d.candidature_id == candidature.pk for d in documents)
        assert all(d.type_document == TypeDocument.AUTRE for d in documents)
        assert all(d.depose_par_id == agent.utilisateur_id for d in documents)
        message = MessageModel.objects.get(conversation_id=conversation.pk)
        message_log = AuditLogModel.objects.get(action=AuditAction.MESSAGE_CREATED)
        assert (
            message_log.object_type,
            message_log.object_id,
            message_log.actor_id,
            message_log.actor_type,
            message_log.details,
        ) == (
            ObjectType.CANDIDATURE,
            candidature.pk,
            agent.utilisateur_id,
            ActorType.AGENT,
            {
                "type": "message",
                "id": str(message.id),
                "related_type": "conversation",
                "related_id": str(conversation.pk),
            },
        )
        document_logs = AuditLogModel.objects.filter(action=AuditAction.DOCUMENT_ADDED)
        assert {
            (log.object_type, log.object_id, log.actor_id, log.actor_type)
            for log in document_logs
        } == {
            (
                ObjectType.CANDIDATURE,
                candidature.pk,
                agent.utilisateur_id,
                ActorType.AGENT,
            )
        }
        assert sorted(log.details["id"] for log in document_logs) == sorted(
            str(d.id) for d in documents
        )
        assert all(
            log.details
            == {
                "type": "document",
                "id": log.details["id"],
                "related_type": "message",
                "related_id": str(message.id),
            }
            for log in document_logs
        )
        listed = authenticated_client.get(url).json()["results"]
        assert [c["uuid"] for c in listed] == [created["uuid"]]

    def test_content_whitespace_is_preserved(self, authenticated_client, contexte):
        *_, url = contexte

        response = _call(authenticated_client, "post", url, content="    code\n")

        assert response.status_code == status.HTTP_201_CREATED
        assert response.json()["last_message_content"] == "    code\n"

    @pytest.mark.parametrize(
        "payload,champ",
        [
            ({"content": "Bonjour"}, "objet"),
            ({"objet": "Convocation"}, "content"),
            (_payload(objet=""), "objet"),
            (_payload(objet="a" * 256), "objet"),
            (_payload(content=""), "content"),
            (_payload(content=" \n\t"), "content"),
        ],
        ids=[
            "missing_objet",
            "missing_content",
            "blank_objet",
            "objet_too_long",
            "blank_content",
            "whitespace_only_content",
        ],
    )
    def test_invalid_payload_is_rejected(
        self, authenticated_client, contexte, payload, champ
    ):
        *_, url = contexte

        response = authenticated_client.post(url, payload, format="multipart")

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert champ in response.json()
        assert not ConversationModel.objects.exists()

    @pytest.mark.parametrize("build_documents", INVALID_DOCUMENTS)
    def test_invalid_documents_are_rejected(
        self, authenticated_client, contexte, build_documents
    ):
        *_, url = contexte

        response = _call(authenticated_client, "post", url, documents=build_documents())

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "documents" in response.json()

    def test_incomplete_uploaded_file_is_a_bad_request(
        self, authenticated_client, contexte
    ):
        *_, url = contexte

        with patch.object(
            DocumentQuerySet, "build_from_upload", side_effect=FichierDeposeIncomplet()
        ):
            response = _call(
                authenticated_client, "post", url, documents=valid_documents()
            )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.json() == {"error": str(FichierDeposeIncomplet())}
