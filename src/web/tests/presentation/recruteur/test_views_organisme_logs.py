from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4

import pytest
from django.urls import reverse
from rest_framework import status

from domain.recruteur.value_objects.roles import (
    AgentOrganismeRole,
    AgentRecrutementRole,
)
from infrastructure.django_apps.commons.enums import AuditAction, ObjectType
from infrastructure.factories.commons.audit_log_django_factory import (
    AuditLogDjangoFactory,
)
from infrastructure.factories.identite.organisme_django_factory import (
    OrganismeDjangoFactory,
    create_organisme_with_agent,
)
from infrastructure.factories.identite.utilisateur_django_factory import (
    UtilisateurDjangoFactory,
)
from infrastructure.factories.ingestion.talentsoft_organisme_django_factory import (
    TalentsoftOrganismeDjangoFactory,
)
from infrastructure.factories.recruteur.recrutement_django_factory import (
    RecrutementAgentDjangoFactory,
    RecrutementDjangoFactory,
)
from infrastructure.factories.referentiel.offer_django_factory import (
    OfferDjangoFactory,
)

LIMITED_PAGE_SIZE = 2
LOGS_COUNT = 3
EXPECTED_QUERY_COUNT = (
    2  # authentification
    + 1  # organisme
    + 1  # agent's role in the organisme
    + 2  # pagination : count + page
)


def _url(organisme_uuid):
    return reverse(
        "recruteur:organisme_logs", kwargs={"organisme_uuid": organisme_uuid}
    )


def _organisme_log(organisme, **kwargs):
    kwargs.setdefault("action", AuditAction.ORGANISME_UPDATED)
    return AuditLogDjangoFactory(
        object_type=ObjectType.ORGANISME, object_id=organisme.pk, **kwargs
    )


def _recrutement_log(recrutement, action=AuditAction.ETAPE_ADDED, **kwargs):
    return AuditLogDjangoFactory(
        object_type=ObjectType.RECRUTEMENT,
        object_id=recrutement.pk,
        action=action,
        **kwargs,
    )


def _offre_log(offre, **kwargs):
    return AuditLogDjangoFactory(
        object_type=ObjectType.OFFRE, object_id=offre.pk, **kwargs
    )


def _direct_link(organisme):
    return {"organisme": organisme}


def _talentsoft_link(organisme):
    return {
        "talentsoft_organisme_entity_code": TalentsoftOrganismeDjangoFactory(
            organisme=organisme
        )
    }


def _superviseur(test_user):
    _, organisme = create_organisme_with_agent(
        role=AgentOrganismeRole.SUPERVISEUR, utilisateur=test_user
    )
    return organisme


@pytest.fixture
def staff_client(api_client):
    api_client.force_login(UtilisateurDjangoFactory(is_staff=True))
    return api_client


def _agent_responsable_of_the_organisme(test_user):
    agent, organisme = create_organisme_with_agent(
        role=AgentOrganismeRole.AGENT, utilisateur=test_user
    )
    RecrutementAgentDjangoFactory(
        recrutement=RecrutementDjangoFactory(organisme=organisme),
        agent=agent,
        role=AgentRecrutementRole.RESPONSABLE.value,
    )
    return organisme.pk


def _another_organisme_for_a_superviseur(test_user):
    _superviseur(test_user)
    return OrganismeDjangoFactory().pk


def _unknown_organisme_for_a_superviseur(test_user):
    _superviseur(test_user)
    return uuid4()


def _unknown_organisme(test_user):
    return uuid4()


def _deleted_organisme(test_user):
    organisme = _superviseur(test_user)
    organisme.supprime_le = datetime.now(tz=timezone.utc)
    organisme.save(update_fields=["supprime_le"])
    return organisme.pk


def _object_ids(response):
    assert response.status_code == status.HTTP_200_OK
    return [log["object_id"] for log in response.json()["results"]]


def _assert_not_found(response):
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {
        "code": "not_found",
        "message": "Ressource introuvable.",
    }


def _one_log_of_each_event_type(test_user):
    organisme = _superviseur(test_user)
    for action in (
        AuditAction.TAG_CREATED,
        AuditAction.ORGANISME_AGENT_ATTACHED,
        AuditAction.ORGANISME_UPDATED,
    ):
        _organisme_log(organisme, action=action)
    return organisme


def _event_names(response):
    assert response.status_code == status.HTTP_200_OK
    return [log["event_name"] for log in response.json()["results"]]


class TestOrganismeLogsView:
    def test_anonymous_access_is_unauthorized(self, api_client):
        response = api_client.get(_url(uuid4()))

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_includes_the_logs_of_the_organisme(self, authenticated_client, test_user):
        organisme = _superviseur(test_user)
        _organisme_log(organisme)

        response = authenticated_client.get(_url(organisme.pk))

        assert _object_ids(response) == [str(organisme.pk)]

    def test_includes_the_logs_of_its_recrutements(
        self, authenticated_client, test_user
    ):
        organisme = _superviseur(test_user)
        recrutement = RecrutementDjangoFactory(organisme=organisme)
        _recrutement_log(recrutement)

        response = authenticated_client.get(_url(organisme.pk))

        assert _object_ids(response) == [str(recrutement.pk)]

    def test_includes_the_logs_of_an_archived_recrutement(
        self, authenticated_client, test_user
    ):
        organisme = _superviseur(test_user)
        recrutement = RecrutementDjangoFactory(organisme=organisme, offre_archivee=True)
        _recrutement_log(recrutement)

        response = authenticated_client.get(_url(organisme.pk))

        assert _object_ids(response) == [str(recrutement.pk)]

    def test_excludes_the_logs_of_another_organisme_and_its_recrutements(
        self, authenticated_client, test_user
    ):
        organisme = _superviseur(test_user)
        other_organisme = OrganismeDjangoFactory()
        _organisme_log(other_organisme)
        _recrutement_log(RecrutementDjangoFactory(organisme=other_organisme))

        response = authenticated_client.get(_url(organisme.pk))

        assert _object_ids(response) == []

    @pytest.mark.parametrize("link", [_direct_link, _talentsoft_link])
    def test_includes_the_logs_of_its_offres(
        self, authenticated_client, test_user, link
    ):
        organisme = _superviseur(test_user)
        offre = OfferDjangoFactory(**link(organisme))
        _offre_log(offre)

        response = authenticated_client.get(_url(organisme.pk))

        assert _object_ids(response) == [str(offre.pk)]

    def test_does_not_mix_an_offre_with_the_recrutement_sharing_its_id(
        self, authenticated_client, test_user
    ):
        organisme = _superviseur(test_user)
        other_organisme = OrganismeDjangoFactory()
        own_offre = OfferDjangoFactory(organisme=organisme)
        _offre_log(own_offre)
        _recrutement_log(
            RecrutementDjangoFactory(offre=own_offre, organisme=other_organisme)
        )
        other_offre = OfferDjangoFactory(organisme=other_organisme)
        _offre_log(other_offre)
        _recrutement_log(
            RecrutementDjangoFactory(offre=other_offre, organisme=organisme)
        )

        response = authenticated_client.get(_url(organisme.pk))

        assert response.status_code == status.HTTP_200_OK
        assert {
            (log["object_type"], log["object_id"]) for log in response.json()["results"]
        } == {
            ("offre", str(own_offre.pk)),
            ("recrutement", str(other_offre.pk)),
        }

    @pytest.mark.parametrize(
        "action",
        [AuditAction.ORGANISME_AGENTS_LISTED, AuditAction.ORGANISME_ETAPES_UPDATED],
    )
    def test_excludes_the_organisme_logs_outside_the_history(
        self, authenticated_client, test_user, action
    ):
        organisme = _superviseur(test_user)
        _organisme_log(organisme, action=action)

        response = authenticated_client.get(_url(organisme.pk))

        assert _object_ids(response) == []

    @pytest.mark.parametrize(
        "action",
        [
            AuditAction.CANDIDATURES_ETAPE_CHANGED,
            AuditAction.RECRUTEMENT_ETAPES_UPDATED,
        ],
    )
    def test_excludes_the_summary_logs_of_a_recrutement(
        self, authenticated_client, test_user, action
    ):
        organisme = _superviseur(test_user)
        recrutement = RecrutementDjangoFactory(organisme=organisme)
        _recrutement_log(recrutement, action=action)

        response = authenticated_client.get(_url(organisme.pk))

        assert _object_ids(response) == []

    def test_excludes_other_object_types_sharing_the_same_identifier(
        self, authenticated_client, test_user
    ):
        organisme = _superviseur(test_user)
        recrutement = RecrutementDjangoFactory(organisme=organisme)
        AuditLogDjangoFactory(
            object_type=ObjectType.CANDIDATURE, object_id=organisme.pk
        )
        AuditLogDjangoFactory(object_type=ObjectType.LEGACY, object_id=recrutement.pk)

        response = authenticated_client.get(_url(organisme.pk))

        assert _object_ids(response) == []

    def test_returns_the_logs_most_recent_first(self, authenticated_client, test_user):
        organisme = _superviseur(test_user)
        recrutement = RecrutementDjangoFactory(organisme=organisme)
        now = datetime.now(tz=timezone.utc)
        _recrutement_log(recrutement, occurred_at=now, details={"name": "recrutement"})
        _organisme_log(
            organisme,
            occurred_at=now - timedelta(days=1),
            details={"name": "organisme"},
        )
        for rank in (1, 2):
            _organisme_log(
                organisme,
                id=UUID(int=rank),
                occurred_at=now - timedelta(days=2),
                details={"name": f"meme-instant-{rank}"},
            )

        response = authenticated_client.get(_url(organisme.pk))

        assert response.status_code == status.HTTP_200_OK
        assert [log["details"]["name"] for log in response.json()["results"]] == [
            "recrutement",
            "organisme",
            "meme-instant-2",
            "meme-instant-1",
        ]

    def test_staff_reads_the_logs(self, staff_client):
        organisme = OrganismeDjangoFactory()
        _organisme_log(organisme)

        response = staff_client.get(_url(organisme.pk))

        assert _object_ids(response) == [str(organisme.pk)]

    @pytest.mark.parametrize(
        ("client_fixture", "prepare"),
        [
            pytest.param(
                "authenticated_client",
                _agent_responsable_of_the_organisme,
                id="agent_even_as_responsable",
            ),
            pytest.param(
                "authenticated_client",
                _another_organisme_for_a_superviseur,
                id="superviseur_of_another_organisme",
            ),
            pytest.param(
                "authenticated_client",
                _unknown_organisme_for_a_superviseur,
                id="unknown_organisme_for_a_superviseur",
            ),
            pytest.param(
                "staff_client",
                _unknown_organisme,
                id="unknown_organisme_for_staff",
            ),
            pytest.param(
                "authenticated_client",
                _deleted_organisme,
                id="deleted_organisme_for_a_superviseur",
            ),
            pytest.param(
                "staff_client",
                _deleted_organisme,
                id="deleted_organisme_for_staff",
            ),
        ],
    )
    def test_is_not_found(self, request, test_user, client_fixture, prepare):
        organisme_uuid = prepare(test_user)

        response = request.getfixturevalue(client_fixture).get(_url(organisme_uuid))

        _assert_not_found(response)

    def test_exposes_the_name_of_an_attached_member(
        self, authenticated_client, test_user
    ):
        organisme = _superviseur(test_user)
        membre = UtilisateurDjangoFactory(first_name="Abbu", last_name="Daï")
        _organisme_log(
            organisme,
            action=AuditAction.ORGANISME_AGENT_ATTACHED,
            details={"type": "agent", "id": str(membre.username), "role": "agent"},
        )

        response = authenticated_client.get(_url(organisme.pk))

        (log,) = response.json()["results"]
        assert (log["membre_prenom"], log["membre_nom"]) == ("Abbu", "Daï")

    def test_exposes_the_changed_fields_when_the_log_has_them(
        self, authenticated_client, test_user
    ):
        organisme = _superviseur(test_user)
        now = datetime.now(tz=timezone.utc)
        _organisme_log(
            organisme,
            occurred_at=now,
            details={"changed_fields": ["nom", "gestion_ats"]},
        )
        _organisme_log(organisme, occurred_at=now - timedelta(days=1))

        response = authenticated_client.get(_url(organisme.pk))

        assert response.status_code == status.HTTP_200_OK
        assert [log["details"] for log in response.json()["results"]] == [
            {"changed_fields": ["nom", "gestion_ats"]},
            {},
        ]

    @pytest.mark.parametrize("offre_archivee", [False, True], ids=["open", "archived"])
    def test_exposes_the_title_of_the_recrutement(
        self, authenticated_client, test_user, offre_archivee
    ):
        organisme = _superviseur(test_user)
        recrutement = RecrutementDjangoFactory(
            organisme=organisme,
            offre_archivee=offre_archivee,
            offre__title="Chargé de mission",
        )
        _recrutement_log(recrutement)

        response = authenticated_client.get(_url(organisme.pk))

        (log,) = response.json()["results"]
        assert log["recrutement_title"] == "Chargé de mission"

    @pytest.mark.parametrize(
        ("write_log", "expected"),
        [
            pytest.param(_offre_log, ("Chargé de mission", ""), id="offre"),
            pytest.param(_recrutement_log, ("", "Chargé de mission"), id="recrutement"),
        ],
    )
    def test_only_exposes_the_title_of_its_own_object(
        self, authenticated_client, test_user, write_log, expected
    ):
        organisme = _superviseur(test_user)
        offre = OfferDjangoFactory(organisme=organisme, title="Chargé de mission")
        write_log(RecrutementDjangoFactory(offre=offre, organisme=organisme))

        response = authenticated_client.get(_url(organisme.pk))

        (log,) = response.json()["results"]
        assert (log["offre_title"], log["recrutement_title"]) == expected

    def test_an_organisme_log_has_an_empty_recrutement_title(
        self, authenticated_client, test_user
    ):
        organisme = _superviseur(test_user)
        RecrutementDjangoFactory(organisme=organisme)
        _organisme_log(organisme)

        response = authenticated_client.get(_url(organisme.pk))

        (log,) = response.json()["results"]
        assert log["recrutement_title"] == ""

    def test_candidat_names_are_empty(self, authenticated_client, test_user):
        organisme = _superviseur(test_user)
        recrutement = RecrutementDjangoFactory(organisme=organisme)
        _organisme_log(organisme)
        _recrutement_log(recrutement)

        response = authenticated_client.get(_url(organisme.pk))

        assert response.status_code == status.HTTP_200_OK
        assert [
            (log["candidat_prenom"], log["candidat_nom"])
            for log in response.json()["results"]
        ] == [("", ""), ("", "")]

    def test_no_log_gives_access_to_a_note(self, authenticated_client, test_user):
        organisme = _superviseur(test_user)
        recrutement = RecrutementDjangoFactory(organisme=organisme)
        _organisme_log(organisme)
        _recrutement_log(recrutement)

        response = authenticated_client.get(_url(organisme.pk))

        assert response.status_code == status.HTTP_200_OK
        assert [log["is_note_accessible"] for log in response.json()["results"]] == [
            False,
            False,
        ]

    def test_limit_param_caps_page_size(self, authenticated_client, test_user):
        organisme = _superviseur(test_user)
        for _ in range(LOGS_COUNT):
            _organisme_log(organisme)

        response = authenticated_client.get(
            _url(organisme.pk), {"limit": LIMITED_PAGE_SIZE}
        )

        assert response.status_code == status.HTTP_200_OK
        body = response.json()
        assert body["count"] == LOGS_COUNT
        assert len(body["results"]) == LIMITED_PAGE_SIZE
        assert body["next"] is not None

    def test_organisme_without_log_returns_an_empty_list(
        self, authenticated_client, test_user
    ):
        organisme = _superviseur(test_user)

        response = authenticated_client.get(_url(organisme.pk))

        assert response.status_code == status.HTTP_200_OK
        body = response.json()
        assert body["count"] == 0
        assert body["results"] == []

    def test_does_not_trigger_n_plus_one_queries(
        self, authenticated_client, test_user, django_assert_num_queries
    ):
        organisme = _superviseur(test_user)
        recrutement = RecrutementDjangoFactory(organisme=organisme)
        for _ in range(LOGS_COUNT):
            _organisme_log(organisme)
            _recrutement_log(recrutement)
            _offre_log(OfferDjangoFactory(organisme=organisme))

        with django_assert_num_queries(EXPECTED_QUERY_COUNT):
            response = authenticated_client.get(_url(organisme.pk))

        assert response.status_code == status.HTTP_200_OK

    @pytest.mark.parametrize(
        ("event_type", "action"),
        [
            ("tags", AuditAction.TAG_CREATED),
            ("members", AuditAction.ORGANISME_AGENT_ATTACHED),
            ("settings", AuditAction.ORGANISME_UPDATED),
        ],
    )
    def test_event_type_param_keeps_only_the_logs_of_that_type(
        self, authenticated_client, test_user, event_type, action
    ):
        organisme = _one_log_of_each_event_type(test_user)

        response = authenticated_client.get(
            _url(organisme.pk), {"event_type": event_type}
        )

        assert _event_names(response) == [action.value]
        assert response.json()["count"] == 1

    def test_several_event_types_keep_the_logs_of_each(
        self, authenticated_client, test_user
    ):
        organisme = _one_log_of_each_event_type(test_user)

        response = authenticated_client.get(
            _url(organisme.pk), {"event_type": ["tags", "settings"]}
        )

        assert sorted(_event_names(response)) == sorted(
            [AuditAction.TAG_CREATED.value, AuditAction.ORGANISME_UPDATED.value]
        )

    def test_unknown_event_type_is_a_bad_request(self, authenticated_client, test_user):
        organisme = _one_log_of_each_event_type(test_user)

        response = authenticated_client.get(
            _url(organisme.pk), {"event_type": "unknown"}
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.json()["code"] == "invalid"
        assert list(response.json()["fields"]) == ["event_type"]
