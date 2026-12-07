from datetime import datetime, timedelta, timezone
from uuid import uuid4

from django.urls import reverse
from rest_framework import status

from domain.recruteur.value_objects.roles import (
    AgentOrganismeRole,
    AgentRecrutementRole,
)
from infrastructure.django_apps.commons.enums import ActorType, AuditAction, ObjectType
from infrastructure.factories.candidate.candidature_django_factory import (
    CandidatureDjangoFactory,
    create_recrutement_and_candidature_for_agent,
)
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
from infrastructure.factories.recruteur.recrutement_django_factory import (
    RecrutementAgentDjangoFactory,
    RecrutementDjangoFactory,
)
from presentation.recruteur.serializers import AuditLogSerializer

INACCESSIBLE = {"error": "Cette candidature n'est pas accessible."}
NOMBRE_LOGS = 3
NOMBRE_LOGS_DE_LA_CANDIDATURE = 2
TAILLE_PAGE_LIMITEE = 2
NOMBRE_REQUETES_ATTENDU = (
    2  # authentification
    + 1  # organisme
    + 1  # agent's role
    + 1  # matching recrutement with organisme
    + 1  # matching candidature with recrutement
    + 2  # pagination : count + page
)


def _url(organisme_uuid, recrutement_uuid, candidature_uuid):
    return reverse(
        "recruteur:organisme_recrutement_candidature_logs",
        kwargs={
            "organisme_uuid": organisme_uuid,
            "recrutement_uuid": recrutement_uuid,
            "candidature_uuid": candidature_uuid,
        },
    )


def _log(candidature, *, actor=None, **kwargs):
    return AuditLogDjangoFactory(
        object_type=ObjectType.CANDIDATURE,
        object_id=candidature.id,
        action=AuditAction.NOTE_ADDED,
        actor_id=actor.username if actor else uuid4(),
        **kwargs,
    )


class TestCandidatureLogsView:
    def test_anonymous_access_is_unauthorized(self, api_client):
        response = api_client.get(_url(uuid4(), uuid4(), uuid4()))

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_agent_without_membership_is_not_found(self, authenticated_client):
        organisme = OrganismeDjangoFactory()
        recrutement = RecrutementDjangoFactory(organisme=organisme)
        candidature = CandidatureDjangoFactory(etape__recrutement=recrutement)
        _log(candidature)

        response = authenticated_client.get(
            _url(organisme.id, recrutement.pk, candidature.id)
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == INACCESSIBLE

    def test_agent_without_recrutement_role_is_not_found(
        self, authenticated_client, test_user
    ):
        _, organisme, recrutement, candidature = (
            create_recrutement_and_candidature_for_agent(
                role=AgentOrganismeRole.AGENT, utilisateur=test_user
            )
        )
        _log(candidature)

        response = authenticated_client.get(
            _url(organisme.id, recrutement.pk, candidature.id)
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == INACCESSIBLE

    def test_unknown_candidature_is_not_found(self, authenticated_client, test_user):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR, utilisateur=test_user
        )
        recrutement = RecrutementDjangoFactory(organisme=organisme)

        response = authenticated_client.get(_url(organisme.id, recrutement.pk, uuid4()))

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == INACCESSIBLE

    def test_candidature_of_another_recrutement_is_not_found(
        self, authenticated_client, test_user
    ):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR, utilisateur=test_user
        )
        recrutement = RecrutementDjangoFactory(organisme=organisme)
        candidature = CandidatureDjangoFactory(
            etape__recrutement=RecrutementDjangoFactory(organisme=organisme)
        )
        _log(candidature)

        response = authenticated_client.get(
            _url(organisme.id, recrutement.pk, candidature.id)
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == INACCESSIBLE

    def test_candidature_without_log_returns_an_empty_list(
        self, authenticated_client, test_user
    ):
        _, organisme, recrutement, candidature = (
            create_recrutement_and_candidature_for_agent(utilisateur=test_user)
        )

        response = authenticated_client.get(
            _url(organisme.id, recrutement.pk, candidature.id)
        )

        assert response.status_code == status.HTTP_200_OK
        body = response.json()
        assert body["count"] == 0
        assert body["results"] == []

    def test_agent_with_a_recrutement_role_reads_the_logs(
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
        _log(candidature)

        response = authenticated_client.get(
            _url(organisme.id, recrutement.pk, candidature.id)
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.json()["count"] == 1

    def test_returns_only_the_logs_of_the_candidature_most_recent_first(
        self, authenticated_client, test_user
    ):
        _, organisme, recrutement, candidature = (
            create_recrutement_and_candidature_for_agent(utilisateur=test_user)
        )
        now = datetime.now(tz=timezone.utc)
        _log(
            candidature,
            occurred_at=now - timedelta(days=2),
            details={"name": "ancien"},
        )
        _log(
            candidature,
            occurred_at=now - timedelta(days=1),
            details={"name": "recent"},
        )
        AuditLogDjangoFactory(
            object_type=ObjectType.CANDIDATURE,
            object_id=CandidatureDjangoFactory().id,
        )
        AuditLogDjangoFactory(
            object_type=ObjectType.RECRUTEMENT, object_id=candidature.id
        )

        response = authenticated_client.get(
            _url(organisme.id, recrutement.pk, candidature.id)
        )

        assert response.status_code == status.HTTP_200_OK
        body = response.json()
        assert body["count"] == NOMBRE_LOGS_DE_LA_CANDIDATURE
        assert [log["name"] for log in body["results"]] == ["recent", "ancien"]

    def test_exposes_the_name_of_agents_and_candidates_and_an_empty_name_when_unknown(
        self, authenticated_client, test_user
    ):
        _, organisme, recrutement, candidature = (
            create_recrutement_and_candidature_for_agent(
                utilisateur=test_user,
                candidature_kwargs={
                    "candidat__utilisateur__first_name": "Nadia",
                    "candidat__utilisateur__last_name": "Haddad",
                },
            )
        )
        now = datetime.now(tz=timezone.utc)
        agent = UtilisateurDjangoFactory(first_name="Camille", last_name="Durand")
        _log(candidature, actor=agent, occurred_at=now)
        _log(
            candidature,
            actor=candidature.candidat.utilisateur,
            actor_type=ActorType.CANDIDAT,
            occurred_at=now - timedelta(days=1),
        )
        _log(candidature, occurred_at=now - timedelta(days=2))

        response = authenticated_client.get(
            _url(organisme.id, recrutement.pk, candidature.id)
        )

        connu, candidat, inconnu = response.json()["results"]
        assert (connu["utilisateur_prenom"], connu["utilisateur_nom"]) == (
            "Camille",
            "Durand",
        )
        assert connu["utilisateur_id"] == str(agent.username)
        assert (candidat["utilisateur_prenom"], candidat["utilisateur_nom"]) == (
            "Nadia",
            "Haddad",
        )
        assert (inconnu["utilisateur_prenom"], inconnu["utilisateur_nom"]) == ("", "")

    def test_limit_param_caps_page_size(self, authenticated_client, test_user):
        _, organisme, recrutement, candidature = (
            create_recrutement_and_candidature_for_agent(utilisateur=test_user)
        )
        for _ in range(NOMBRE_LOGS):
            _log(candidature)

        response = authenticated_client.get(
            _url(organisme.id, recrutement.pk, candidature.id),
            {"limit": TAILLE_PAGE_LIMITEE},
        )

        assert response.status_code == status.HTTP_200_OK
        body = response.json()
        assert body["count"] == NOMBRE_LOGS
        assert len(body["results"]) == TAILLE_PAGE_LIMITEE
        assert body["next"] is not None

    def test_does_not_trigger_n_plus_one_queries(
        self, authenticated_client, test_user, django_assert_num_queries
    ):
        _, organisme, recrutement, candidature = (
            create_recrutement_and_candidature_for_agent(utilisateur=test_user)
        )
        for _ in range(5):
            _log(candidature, actor=UtilisateurDjangoFactory())

        with django_assert_num_queries(NOMBRE_REQUETES_ATTENDU):
            response = authenticated_client.get(
                _url(organisme.id, recrutement.pk, candidature.id)
            )

        assert response.status_code == status.HTTP_200_OK


def _serialize(**details):
    log = AuditLogDjangoFactory.build(details=details)
    log.utilisateur_prenom = "Marie"
    log.utilisateur_nom = "Martin"
    return AuditLogSerializer(log).data


def test_serializer_exposes_the_type_related_type_and_name_of_details():
    data = _serialize(
        type="tag", id=str(uuid4()), name="Urgent", related_type="note", related_id="x"
    )

    assert (data["type"], data["related_type"], data["name"]) == (
        "tag",
        "note",
        "Urgent",
    )


def test_serializer_returns_null_when_details_are_empty():
    data = _serialize()

    assert (data["type"], data["related_type"], data["name"]) == (None, None, None)
