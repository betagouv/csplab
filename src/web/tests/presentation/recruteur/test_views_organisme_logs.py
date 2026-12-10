from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4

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
from infrastructure.factories.recruteur.recrutement_django_factory import (
    RecrutementAgentDjangoFactory,
    RecrutementDjangoFactory,
)

NOMBRE_LOGS = 3
NOMBRE_REQUETES_ATTENDU = (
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


def _recrutement_log(recrutement, **kwargs):
    return AuditLogDjangoFactory(
        object_type=ObjectType.RECRUTEMENT,
        object_id=recrutement.pk,
        action=AuditAction.RECRUTEMENT_ETAPES_UPDATED,
        **kwargs,
    )


def _superviseur(test_user):
    _, organisme = create_organisme_with_agent(
        role=AgentOrganismeRole.SUPERVISEUR, utilisateur=test_user
    )
    return organisme


def _object_ids(response):
    assert response.status_code == status.HTTP_200_OK
    return [log["object_id"] for log in response.json()["results"]]


def _assert_not_found(response):
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {"error": "Not found."}


class TestOrganismeLogsView:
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
        autre_organisme = OrganismeDjangoFactory()
        _organisme_log(autre_organisme)
        _recrutement_log(RecrutementDjangoFactory(organisme=autre_organisme))

        response = authenticated_client.get(_url(organisme.pk))

        assert _object_ids(response) == []

    def test_excludes_the_consultation_of_the_members_list(
        self, authenticated_client, test_user
    ):
        organisme = _superviseur(test_user)
        _organisme_log(organisme, action=AuditAction.ORGANISME_AGENTS_LISTED)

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
        for rang in (1, 2):
            _organisme_log(
                organisme,
                id=UUID(int=rang),
                occurred_at=now - timedelta(days=2),
                details={"name": f"meme-instant-{rang}"},
            )

        response = authenticated_client.get(_url(organisme.pk))

        assert response.status_code == status.HTTP_200_OK
        assert [log["details"]["name"] for log in response.json()["results"]] == [
            "recrutement",
            "organisme",
            "meme-instant-2",
            "meme-instant-1",
        ]

    def test_staff_reads_the_logs(self, api_client):
        organisme = OrganismeDjangoFactory()
        _organisme_log(organisme)
        api_client.force_login(UtilisateurDjangoFactory(is_staff=True))

        response = api_client.get(_url(organisme.pk))

        assert _object_ids(response) == [str(organisme.pk)]

    def test_agent_of_the_organisme_is_not_found_even_as_responsable(
        self, authenticated_client, test_user
    ):
        agent, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.AGENT, utilisateur=test_user
        )
        RecrutementAgentDjangoFactory(
            recrutement=RecrutementDjangoFactory(organisme=organisme),
            agent=agent,
            role=AgentRecrutementRole.RESPONSABLE.value,
        )

        _assert_not_found(authenticated_client.get(_url(organisme.pk)))

    def test_superviseur_of_another_organisme_is_not_found(
        self, authenticated_client, test_user
    ):
        _superviseur(test_user)
        autre_organisme = OrganismeDjangoFactory()

        _assert_not_found(authenticated_client.get(_url(autre_organisme.pk)))

    def test_unknown_organisme_is_not_found(self, authenticated_client, test_user):
        _superviseur(test_user)

        _assert_not_found(authenticated_client.get(_url(uuid4())))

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
        for _ in range(NOMBRE_LOGS):
            _organisme_log(organisme)
            _recrutement_log(recrutement)

        with django_assert_num_queries(NOMBRE_REQUETES_ATTENDU):
            response = authenticated_client.get(_url(organisme.pk))

        assert response.status_code == status.HTTP_200_OK
