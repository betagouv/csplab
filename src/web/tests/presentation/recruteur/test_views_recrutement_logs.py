from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4

import pytest
from django.urls import reverse
from rest_framework import status

from domain.recruteur.value_objects.roles import (
    AgentOrganismeRole,
    AgentRecrutementRole,
)
from infrastructure.django_apps.commons.enums import (
    ActorType,
    AuditAction,
    ObjectType,
)
from infrastructure.factories.candidate.candidature_django_factory import (
    CandidatureDjangoFactory,
    create_recrutement_and_candidature_for_agent,
    create_recrutement_with_candidature,
)
from infrastructure.factories.commons.audit_log_django_factory import (
    AuditLogDjangoFactory,
)
from infrastructure.factories.identite.organisme_django_factory import (
    create_organisme_with_agent,
)
from infrastructure.factories.recruteur.recrutement_django_factory import (
    RecrutementAgentDjangoFactory,
)

LIMITED_PAGE_SIZE = 2
LOGS_COUNT = 3
EXPECTED_QUERY_COUNT = (
    2  # authentification
    + 1  # organisme
    + 1  # agent's role in the organisme
    + 1  # agent's role in the recrutement
    + 1  # matching recrutement with organisme
    + 2  # pagination : count + page
)


def _url(organisme_uuid, recrutement_uuid):
    return reverse(
        "recruteur:organisme_recrutement_logs",
        kwargs={
            "organisme_uuid": organisme_uuid,
            "recrutement_uuid": recrutement_uuid,
        },
    )


def _recrutement_log(recrutement, action=AuditAction.ETAPE_ADDED, **kwargs):
    return AuditLogDjangoFactory(
        object_type=ObjectType.RECRUTEMENT,
        object_id=recrutement.pk,
        action=action,
        **kwargs,
    )


def _candidature_log(
    candidature, action=AuditAction.CANDIDATURE_ETAPE_CHANGED, **kwargs
):
    return AuditLogDjangoFactory(
        object_type=ObjectType.CANDIDATURE,
        object_id=candidature.id,
        action=action,
        **kwargs,
    )


def _membre(recrutement, **kwargs):
    return RecrutementAgentDjangoFactory(
        recrutement=recrutement,
        agent__utilisateur__first_name="Abbu",
        agent__utilisateur__last_name="Daï",
        **kwargs,
    )


def _assert_not_found(response):
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {
        "code": "not_found",
        "message": "Ressource introuvable.",
    }


def _one_log_of_each_event_type(test_user):
    _, organisme, recrutement, candidature = (
        create_recrutement_and_candidature_for_agent(utilisateur=test_user)
    )
    for action in (
        AuditAction.CANDIDATURE_ETAPE_CHANGED,
        AuditAction.MESSAGE_CREATED,
        AuditAction.NOTE_ADDED,
        AuditAction.CANDIDATURE_TAG_ATTACHED,
    ):
        _candidature_log(candidature, action=action)
    _recrutement_log(recrutement, action=AuditAction.RECRUTEMENT_AGENT_ADDED)
    _recrutement_log(recrutement, action=AuditAction.ETAPE_ADDED)
    return organisme, recrutement


def _event_names(response):
    assert response.status_code == status.HTTP_200_OK
    return [log["event_name"] for log in response.json()["results"]]


def _agent_outside_the_organisme(test_user):
    create_organisme_with_agent(utilisateur=test_user)
    recrutement, _ = create_recrutement_with_candidature()
    return recrutement.organisme_id, recrutement.pk


def _agent_without_recrutement_role(test_user):
    _, organisme, recrutement, _ = create_recrutement_and_candidature_for_agent(
        role=AgentOrganismeRole.AGENT, utilisateur=test_user
    )
    return organisme.id, recrutement.pk


def _unknown_organisme(test_user):
    _, _, recrutement, _ = create_recrutement_and_candidature_for_agent(
        utilisateur=test_user
    )
    return uuid4(), recrutement.pk


def _unknown_recrutement(test_user):
    _, organisme = create_organisme_with_agent(
        role=AgentOrganismeRole.SUPERVISEUR, utilisateur=test_user
    )
    return organisme.id, uuid4()


def _recrutement_of_another_organisme_for_a_superviseur(test_user):
    _, organisme = create_organisme_with_agent(
        role=AgentOrganismeRole.SUPERVISEUR, utilisateur=test_user
    )
    other_recrutement, _ = create_recrutement_with_candidature()
    return organisme.id, other_recrutement.pk


class TestRecrutementLogsView:
    def test_anonymous_access_is_unauthorized(self, api_client):
        response = api_client.get(_url(uuid4(), uuid4()))

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    @pytest.mark.parametrize(
        "prepare",
        [
            _agent_outside_the_organisme,
            _agent_without_recrutement_role,
            _unknown_organisme,
            _unknown_recrutement,
            _recrutement_of_another_organisme_for_a_superviseur,
        ],
        ids=lambda prepare: prepare.__name__.removeprefix("_"),
    )
    def test_is_not_found(self, authenticated_client, test_user, prepare):
        organisme_uuid, recrutement_uuid = prepare(test_user)

        response = authenticated_client.get(_url(organisme_uuid, recrutement_uuid))

        _assert_not_found(response)

    def test_recrutement_without_log_returns_an_empty_list(
        self, authenticated_client, test_user
    ):
        _, organisme, recrutement, _ = create_recrutement_and_candidature_for_agent(
            utilisateur=test_user
        )

        response = authenticated_client.get(_url(organisme.id, recrutement.pk))

        assert response.status_code == status.HTTP_200_OK
        body = response.json()
        assert body["count"] == 0
        assert body["results"] == []

    def test_member_of_the_recrutement_reads_the_logs(
        self, authenticated_client, test_user
    ):
        agent, organisme, recrutement, candidature = (
            create_recrutement_and_candidature_for_agent(
                role=AgentOrganismeRole.AGENT, utilisateur=test_user
            )
        )
        RecrutementAgentDjangoFactory(
            recrutement=recrutement,
            agent=agent,
            role=AgentRecrutementRole.CONTRIBUTEUR.value,
        )
        _candidature_log(candidature)

        response = authenticated_client.get(_url(organisme.id, recrutement.pk))

        assert response.status_code == status.HTTP_200_OK
        assert response.json()["count"] == 1

    def test_returns_the_logs_of_the_recrutement_and_its_candidatures_most_recent_first(
        self, authenticated_client, test_user
    ):
        _, organisme, recrutement, candidature = (
            create_recrutement_and_candidature_for_agent(utilisateur=test_user)
        )
        other_candidature = CandidatureDjangoFactory(etape__recrutement=recrutement)
        now = datetime.now(tz=timezone.utc)
        _candidature_log(candidature, occurred_at=now, details={"name": "candidature"})
        _recrutement_log(
            recrutement,
            occurred_at=now - timedelta(days=1),
            details={"name": "recrutement"},
        )
        for rank in (1, 2):
            _candidature_log(
                other_candidature,
                id=UUID(int=rank),
                occurred_at=now - timedelta(days=2),
                details={"name": f"meme-instant-{rank}"},
            )

        response = authenticated_client.get(_url(organisme.id, recrutement.pk))

        assert response.status_code == status.HTTP_200_OK
        assert [log["details"]["name"] for log in response.json()["results"]] == [
            "candidature",
            "recrutement",
            "meme-instant-2",
            "meme-instant-1",
        ]

    def test_excludes_the_logs_of_another_recrutement_and_its_candidatures(
        self, authenticated_client, test_user
    ):
        _, organisme, recrutement, candidature = (
            create_recrutement_and_candidature_for_agent(utilisateur=test_user)
        )
        other_recrutement, other_candidature = create_recrutement_with_candidature(
            organisme
        )
        _candidature_log(candidature)
        _recrutement_log(other_recrutement)
        _candidature_log(other_candidature)

        response = authenticated_client.get(_url(organisme.id, recrutement.pk))

        assert response.status_code == status.HTTP_200_OK
        assert [log["object_id"] for log in response.json()["results"]] == [
            str(candidature.id)
        ]

    def test_excludes_other_object_types_sharing_the_same_identifier(
        self, authenticated_client, test_user
    ):
        _, organisme, recrutement, candidature = (
            create_recrutement_and_candidature_for_agent(utilisateur=test_user)
        )
        AuditLogDjangoFactory(
            object_type=ObjectType.ORGANISME, object_id=recrutement.pk
        )
        AuditLogDjangoFactory(object_type=ObjectType.LEGACY, object_id=candidature.id)

        response = authenticated_client.get(_url(organisme.id, recrutement.pk))

        assert response.status_code == status.HTTP_200_OK
        assert response.json()["count"] == 0

    @pytest.mark.parametrize(
        "action",
        [
            AuditAction.CANDIDATURES_ETAPE_CHANGED,
            AuditAction.RECRUTEMENT_ETAPES_UPDATED,
        ],
    )
    def test_excludes_the_summary_logs(self, authenticated_client, test_user, action):
        _, organisme, recrutement, candidature = (
            create_recrutement_and_candidature_for_agent(utilisateur=test_user)
        )
        _candidature_log(candidature)
        _recrutement_log(recrutement, action=action)

        response = authenticated_client.get(_url(organisme.id, recrutement.pk))

        assert response.status_code == status.HTTP_200_OK
        assert [log["object_id"] for log in response.json()["results"]] == [
            str(candidature.id)
        ]

    def test_exposes_the_details_the_object_and_the_candidate_of_a_candidature_log(
        self, authenticated_client, test_user
    ):
        _, organisme, recrutement, candidature = (
            create_recrutement_and_candidature_for_agent(
                utilisateur=test_user,
                candidature_kwargs={
                    "candidat__utilisateur__first_name": "Carole",
                    "candidat__utilisateur__last_name": "Marceo",
                },
            )
        )
        etape_id = str(uuid4())
        _candidature_log(
            candidature, details={"type": "etape", "id": etape_id, "name": "Entretien"}
        )

        response = authenticated_client.get(_url(organisme.id, recrutement.pk))

        (log,) = response.json()["results"]
        assert log["object_type"] == ObjectType.CANDIDATURE
        assert log["object_id"] == str(candidature.id)
        assert log["details"] == {"type": "etape", "id": etape_id, "name": "Entretien"}
        assert (log["candidat_prenom"], log["candidat_nom"]) == ("Carole", "Marceo")
        assert (log["membre_prenom"], log["membre_nom"]) == ("", "")

    def test_exposes_the_name_of_an_added_member(self, authenticated_client, test_user):
        _, organisme, recrutement, _ = create_recrutement_and_candidature_for_agent(
            utilisateur=test_user
        )
        membre = _membre(recrutement)
        _recrutement_log(
            recrutement,
            action=AuditAction.RECRUTEMENT_AGENT_ADDED,
            details={"type": "agent", "id": str(membre.agent_id), "role": "recruteur"},
        )

        response = authenticated_client.get(_url(organisme.id, recrutement.pk))

        (log,) = response.json()["results"]
        assert (log["membre_prenom"], log["membre_nom"]) == ("Abbu", "Daï")

    def test_exposes_the_name_of_a_tagged_member(self, authenticated_client, test_user):
        _, organisme, recrutement, _ = create_recrutement_and_candidature_for_agent(
            utilisateur=test_user
        )
        membre = _membre(recrutement)
        _recrutement_log(
            recrutement,
            action=AuditAction.RECRUTEMENT_AGENT_TAG_ATTACHED,
            details={
                "type": "tag",
                "id": str(uuid4()),
                "name": "BRH",
                "related_type": "agent",
                "related_id": str(membre.agent_id),
            },
        )

        response = authenticated_client.get(_url(organisme.id, recrutement.pk))

        (log,) = response.json()["results"]
        assert (log["membre_prenom"], log["membre_nom"]) == ("Abbu", "Daï")

    def test_keeps_the_name_of_a_revoked_member(self, authenticated_client, test_user):
        _, organisme, recrutement, _ = create_recrutement_and_candidature_for_agent(
            utilisateur=test_user
        )
        membre = _membre(recrutement, date_revocation=datetime.now(tz=timezone.utc))
        _recrutement_log(
            recrutement,
            action=AuditAction.RECRUTEMENT_AGENT_REVOKED,
            details={
                "type": "agent",
                "id": str(membre.agent_id),
                "cause": "revocation",
            },
        )

        response = authenticated_client.get(_url(organisme.id, recrutement.pk))

        (log,) = response.json()["results"]
        assert (log["membre_prenom"], log["membre_nom"]) == ("Abbu", "Daï")

    def test_a_system_log_has_no_author(self, authenticated_client, test_user):
        _, organisme, recrutement, _ = create_recrutement_and_candidature_for_agent(
            utilisateur=test_user
        )
        _recrutement_log(recrutement, actor_type=ActorType.SYSTEM, actor_id=None)

        response = authenticated_client.get(_url(organisme.id, recrutement.pk))

        assert response.status_code == status.HTTP_200_OK
        (log,) = response.json()["results"]
        assert log["actor_type"] == "systeme"
        assert log["utilisateur_id"] is None
        assert (log["utilisateur_prenom"], log["utilisateur_nom"]) == ("", "")

    def test_exposes_an_empty_name_for_an_unknown_member(
        self, authenticated_client, test_user
    ):
        _, organisme, recrutement, _ = create_recrutement_and_candidature_for_agent(
            utilisateur=test_user
        )
        _recrutement_log(
            recrutement,
            action=AuditAction.RECRUTEMENT_AGENT_REVOKED,
            details={"type": "agent", "id": str(uuid4())},
        )

        response = authenticated_client.get(_url(organisme.id, recrutement.pk))

        (log,) = response.json()["results"]
        assert (log["membre_prenom"], log["membre_nom"]) == ("", "")

    def test_a_recrutement_log_has_an_empty_candidate_name(
        self, authenticated_client, test_user
    ):
        _, organisme, recrutement, _ = create_recrutement_and_candidature_for_agent(
            utilisateur=test_user
        )
        _recrutement_log(recrutement)

        response = authenticated_client.get(_url(organisme.id, recrutement.pk))

        (log,) = response.json()["results"]
        assert log["object_type"] == ObjectType.RECRUTEMENT
        assert (log["candidat_prenom"], log["candidat_nom"]) == ("", "")

    def test_recrutement_title_is_empty(self, authenticated_client, test_user):
        _, organisme, recrutement, _ = create_recrutement_and_candidature_for_agent(
            utilisateur=test_user
        )
        _recrutement_log(recrutement)

        response = authenticated_client.get(_url(organisme.id, recrutement.pk))

        (log,) = response.json()["results"]
        assert log["recrutement_title"] == ""

    def test_limit_param_caps_page_size(self, authenticated_client, test_user):
        _, organisme, recrutement, candidature = (
            create_recrutement_and_candidature_for_agent(utilisateur=test_user)
        )
        for _ in range(LOGS_COUNT):
            _candidature_log(candidature)

        response = authenticated_client.get(
            _url(organisme.id, recrutement.pk), {"limit": LIMITED_PAGE_SIZE}
        )

        assert response.status_code == status.HTTP_200_OK
        body = response.json()
        assert body["count"] == LOGS_COUNT
        assert len(body["results"]) == LIMITED_PAGE_SIZE
        assert body["next"] is not None

    def test_does_not_trigger_n_plus_one_queries(
        self, authenticated_client, test_user, django_assert_num_queries
    ):
        agent, organisme, recrutement, candidature = (
            create_recrutement_and_candidature_for_agent(
                role=AgentOrganismeRole.AGENT, utilisateur=test_user
            )
        )
        RecrutementAgentDjangoFactory(
            recrutement=recrutement,
            agent=agent,
            role=AgentRecrutementRole.RECRUTEUR.value,
        )
        other_candidature = CandidatureDjangoFactory(etape__recrutement=recrutement)
        for _ in range(LOGS_COUNT):
            _candidature_log(candidature)
            _candidature_log(other_candidature)
            _recrutement_log(recrutement)

        with django_assert_num_queries(EXPECTED_QUERY_COUNT):
            response = authenticated_client.get(_url(organisme.id, recrutement.pk))

        assert response.status_code == status.HTTP_200_OK

    @pytest.mark.parametrize(
        ("event_type", "action"),
        [
            ("candidature_etapes", AuditAction.CANDIDATURE_ETAPE_CHANGED),
            ("messages", AuditAction.MESSAGE_CREATED),
            ("notes_documents", AuditAction.NOTE_ADDED),
            ("tags", AuditAction.CANDIDATURE_TAG_ATTACHED),
            ("members", AuditAction.RECRUTEMENT_AGENT_ADDED),
            ("settings", AuditAction.ETAPE_ADDED),
        ],
    )
    def test_event_type_param_keeps_only_the_logs_of_that_type(
        self, authenticated_client, test_user, event_type, action
    ):
        organisme, recrutement = _one_log_of_each_event_type(test_user)

        response = authenticated_client.get(
            _url(organisme.id, recrutement.pk), {"event_type": event_type}
        )

        assert _event_names(response) == [action.value]
        assert response.json()["count"] == 1

    def test_several_event_types_keep_the_logs_of_each(
        self, authenticated_client, test_user
    ):
        organisme, recrutement = _one_log_of_each_event_type(test_user)

        response = authenticated_client.get(
            _url(organisme.id, recrutement.pk),
            {"event_type": ["messages", "members"]},
        )

        assert sorted(_event_names(response)) == sorted(
            [
                AuditAction.MESSAGE_CREATED.value,
                AuditAction.RECRUTEMENT_AGENT_ADDED.value,
            ]
        )

    def test_unknown_event_type_is_a_bad_request(self, authenticated_client, test_user):
        organisme, recrutement = _one_log_of_each_event_type(test_user)

        response = authenticated_client.get(
            _url(organisme.id, recrutement.pk), {"event_type": "unknown"}
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.json()["code"] == "invalid"
        assert list(response.json()["fields"]) == ["event_type"]
