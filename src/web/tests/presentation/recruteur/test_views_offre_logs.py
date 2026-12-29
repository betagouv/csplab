from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4

import pytest
from django.urls import reverse
from rest_framework import status

from domain.recruteur.value_objects.roles import AgentOrganismeRole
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
    + 1  # matching offre with organisme
    + 2  # pagination : count + page
)


def _url(organisme_uuid, offre_uuid):
    return reverse(
        "recruteur:organisme_offre_logs",
        kwargs={"organisme_uuid": organisme_uuid, "offre_uuid": offre_uuid},
    )


def _offre_log(offre, **kwargs):
    return AuditLogDjangoFactory(
        object_type=ObjectType.OFFRE, object_id=offre.pk, **kwargs
    )


def _organisme_of(test_user, role=AgentOrganismeRole.SUPERVISEUR):
    _, organisme = create_organisme_with_agent(role=role, utilisateur=test_user)
    return organisme


def _superviseur(test_user):
    return _organisme_of(test_user)


def _agent_without_recrutement(test_user):
    return _organisme_of(test_user, role=AgentOrganismeRole.AGENT)


def _staff(test_user):
    test_user.is_staff = True
    test_user.save(update_fields=["is_staff"])
    return OrganismeDjangoFactory()


def _revoked_member(test_user):
    organisme = _organisme_of(test_user)
    organisme.agents_liaisons.update(date_revocation=datetime.now(tz=timezone.utc))
    return organisme.pk, OfferDjangoFactory(organisme=organisme).pk


def _superviseur_of_another_organisme(test_user):
    _organisme_of(test_user)
    organisme = OrganismeDjangoFactory()
    return organisme.pk, OfferDjangoFactory(organisme=organisme).pk


def _offre_of_another_organisme_via_talentsoft(test_user):
    talentsoft_organisme = TalentsoftOrganismeDjangoFactory(
        organisme=OrganismeDjangoFactory()
    )
    offre = OfferDjangoFactory(talentsoft_organisme_entity_code=talentsoft_organisme)
    return _organisme_of(test_user).pk, offre.pk


def _offre_without_organisme(test_user):
    return _organisme_of(test_user).pk, OfferDjangoFactory().pk


def _unknown_offre(test_user):
    return _organisme_of(test_user).pk, uuid4()


def _name(prepare):
    return prepare.__name__.removeprefix("_")


class TestOffreLogsView:
    def test_anonymous_access_is_unauthorized(self, api_client):
        response = api_client.get(_url(uuid4(), uuid4()))

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    @pytest.mark.parametrize(
        "prepare", [_superviseur, _agent_without_recrutement, _staff], ids=_name
    )
    def test_reads_the_logs(self, authenticated_client, test_user, prepare):
        organisme = prepare(test_user)
        offre = OfferDjangoFactory(organisme=organisme)
        _offre_log(offre)

        response = authenticated_client.get(_url(organisme.pk, offre.pk))

        assert response.status_code == status.HTTP_200_OK
        assert [log["object_id"] for log in response.json()["results"]] == [
            str(offre.pk)
        ]

    def test_reads_the_logs_of_an_archived_offre(self, authenticated_client, test_user):
        organisme = _superviseur(test_user)
        offre = OfferDjangoFactory(
            organisme=organisme, archived_at=datetime.now(tz=timezone.utc)
        )
        _offre_log(offre)

        response = authenticated_client.get(_url(organisme.pk, offre.pk))

        assert response.status_code == status.HTTP_200_OK
        assert response.json()["count"] == 1

    @pytest.mark.parametrize(
        "prepare",
        [
            _revoked_member,
            _superviseur_of_another_organisme,
            _offre_of_another_organisme_via_talentsoft,
            _offre_without_organisme,
            _unknown_offre,
        ],
        ids=_name,
    )
    def test_is_not_found(self, authenticated_client, test_user, prepare):
        organisme_uuid, offre_uuid = prepare(test_user)

        response = authenticated_client.get(_url(organisme_uuid, offre_uuid))

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == {
            "code": "not_found",
            "message": "Ressource introuvable.",
        }

    def test_returns_the_logs_most_recent_first(self, authenticated_client, test_user):
        organisme = _superviseur(test_user)
        offre = OfferDjangoFactory(organisme=organisme)
        now = datetime.now(tz=timezone.utc)
        for rank in (1, 2):
            _offre_log(
                offre,
                id=UUID(int=rank),
                occurred_at=now - timedelta(days=1),
                details={"name": f"same-instant-{rank}"},
            )
        _offre_log(offre, occurred_at=now, details={"name": "latest"})

        response = authenticated_client.get(_url(organisme.pk, offre.pk))

        assert response.status_code == status.HTTP_200_OK
        assert [log["details"]["name"] for log in response.json()["results"]] == [
            "latest",
            "same-instant-2",
            "same-instant-1",
        ]

    def test_excludes_the_logs_of_another_offre(self, authenticated_client, test_user):
        organisme = _superviseur(test_user)
        offre = OfferDjangoFactory(organisme=organisme)
        _offre_log(offre)
        _offre_log(OfferDjangoFactory(organisme=organisme))

        response = authenticated_client.get(_url(organisme.pk, offre.pk))

        assert response.status_code == status.HTTP_200_OK
        assert [log["object_id"] for log in response.json()["results"]] == [
            str(offre.pk)
        ]

    def test_excludes_the_logs_of_its_recrutement(
        self, authenticated_client, test_user
    ):
        organisme = _superviseur(test_user)
        offre = OfferDjangoFactory(organisme=organisme)
        recrutement = RecrutementDjangoFactory(offre=offre, organisme=organisme)
        AuditLogDjangoFactory(
            object_type=ObjectType.RECRUTEMENT,
            object_id=recrutement.pk,
            action=AuditAction.ETAPE_ADDED,
        )

        response = authenticated_client.get(_url(organisme.pk, offre.pk))

        assert response.status_code == status.HTTP_200_OK
        assert response.json()["results"] == []

    def test_limit_param_caps_page_size(self, authenticated_client, test_user):
        organisme = _superviseur(test_user)
        offre = OfferDjangoFactory(organisme=organisme)
        for _ in range(LOGS_COUNT):
            _offre_log(offre)

        response = authenticated_client.get(
            _url(organisme.pk, offre.pk), {"limit": LIMITED_PAGE_SIZE}
        )

        assert response.status_code == status.HTTP_200_OK
        body = response.json()
        assert body["count"] == LOGS_COUNT
        assert len(body["results"]) == LIMITED_PAGE_SIZE

    def test_does_not_trigger_n_plus_one_queries(
        self, authenticated_client, test_user, django_assert_num_queries
    ):
        organisme = _superviseur(test_user)
        offre = OfferDjangoFactory(organisme=organisme)
        for _ in range(LOGS_COUNT):
            _offre_log(offre, actor_id=UtilisateurDjangoFactory().username)

        with django_assert_num_queries(EXPECTED_QUERY_COUNT):
            response = authenticated_client.get(_url(organisme.pk, offre.pk))

        assert response.status_code == status.HTTP_200_OK
