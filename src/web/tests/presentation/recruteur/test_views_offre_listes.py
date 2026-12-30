from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from django.urls import reverse
from referentiel.value_objects.source_type import SourceType
from rest_framework import status

from domain.recruteur.value_objects.roles import (
    AgentOffreRole,
    AgentOrganismeRole,
    AgentRecrutementRole,
)
from infrastructure.django_apps.referentiel.models.offer import (
    OfferModel,
    OfferStatus,
    UnpublicationReason,
)
from infrastructure.factories.candidate.candidature_django_factory import (
    CandidatureDjangoFactory,
)
from infrastructure.factories.identite.organisme_django_factory import (
    OrganismeDjangoFactory,
    create_organisme_with_agent,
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
from presentation.commons.pagination import PageNumberLimitPagination

NOW = datetime(2026, 12, 1, tzinfo=UTC)

LIMITED_PAGE_SIZE = 2
OFFRES_COUNT = 3

EXPECTED_QUERY_COUNT = (
    2  # authentication
    + 1  # organisme
    + 1  # agent's role in the organisme
    + 2  # pagination: count + page
    + 1  # localisations
    + 1  # recrutements
    + 1  # responsables
    + 1  # agent's offre role
    + 1  # organisme's gestion_ats
    + 1  # counters
)

PUBLISHED = {"status": OfferStatus.PUBLISHED}
UNPUBLISHED = {
    "status": OfferStatus.UNPUBLISHED,
    "unpublication_reason": UnpublicationReason.PAUSED,
}
ARCHIVED = {"archived_at": NOW}
DRAFT = {"status": OfferStatus.DRAFT}

ENDPOINTS = ["organisme_offres", "organisme_offres_brouillons"]

LISTS = [
    pytest.param("organisme_offres_brouillons", {}, DRAFT, id="brouillons"),
    pytest.param("organisme_offres", {"statut": "publiee"}, PUBLISHED, id="publiees"),
    pytest.param(
        "organisme_offres", {"statut": "depubliee"}, UNPUBLISHED, id="depubliees"
    ),
    pytest.param("organisme_offres", {"statut": "archivee"}, ARCHIVED, id="archivees"),
]


def _url(organisme_uuid, name="organisme_offres"):
    return reverse(f"recruteur:{name}", kwargs={"organisme_uuid": organisme_uuid})


def _organisme_of(test_user, role=AgentOrganismeRole.SUPERVISEUR):
    _, organisme = create_organisme_with_agent(role=role, utilisateur=test_user)
    return organisme


def _superviseur(test_user):
    return _organisme_of(test_user)


def _agent_without_recrutement(test_user):
    return _organisme_of(test_user, role=AgentOrganismeRole.AGENT)


def _agent_with(offre_role):
    def prepare(test_user):
        organisme = _agent_without_recrutement(test_user)
        organisme.agents_liaisons.update(offre_role=offre_role.value)
        return organisme

    return prepare


def _staff(test_user):
    test_user.is_staff = True
    test_user.save(update_fields=["is_staff"])
    return OrganismeDjangoFactory()


def _revoked_member(test_user):
    organisme = _organisme_of(test_user)
    organisme.agents_liaisons.update(date_revocation=NOW)
    return organisme.pk


def _member_of_another_organisme(test_user):
    _organisme_of(test_user)
    return OrganismeDjangoFactory().pk


def _unknown_organisme(test_user):
    return uuid4()


def _name(prepare):
    return prepare.__name__.removeprefix("_")


@pytest.fixture(name="organisme")
def organisme_fixture(test_user):
    return _organisme_of(test_user)


def _uuids(response):
    return [offre["uuid"] for offre in response.json()["results"]]


@pytest.mark.parametrize("name", ENDPOINTS)
class TestOffreListesAccess:
    def test_anonymous_access_is_unauthorized(self, api_client, name):
        response = api_client.get(_url(uuid4(), name))

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    @pytest.mark.parametrize(
        "prepare",
        [_revoked_member, _member_of_another_organisme, _unknown_organisme],
        ids=_name,
    )
    def test_is_not_found(self, authenticated_client, test_user, name, prepare):
        response = authenticated_client.get(_url(prepare(test_user), name))

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == {
            "code": "not_found",
            "message": "Ressource introuvable.",
        }

    def test_unknown_sort_is_invalid(self, authenticated_client, organisme, name):
        response = authenticated_client.get(_url(organisme.pk, name), {"tri": "nom"})

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert list(response.json()["fields"]) == ["tri"]


class TestOffreListes:
    @pytest.mark.parametrize("prepare", [_agent_without_recrutement, _staff], ids=_name)
    def test_reads_the_offres(self, authenticated_client, test_user, prepare):
        organisme = prepare(test_user)
        offre = OfferDjangoFactory(organisme=organisme)

        response = authenticated_client.get(_url(organisme.pk))

        assert response.status_code == status.HTTP_200_OK
        assert _uuids(response) == [str(offre.pk)]

    @pytest.mark.parametrize(
        "prepare,expected",
        [
            (_agent_with(AgentOffreRole.LECTEUR), "consulter"),
            (_agent_with(AgentOffreRole.REDACTEUR), "consulter dupliquer"),
            (
                _agent_with(AgentOffreRole.PUBLICATEUR),
                "consulter dupliquer modifier mettre_en_pause prolonger",
            ),
            (_superviseur, "consulter dupliquer modifier mettre_en_pause prolonger"),
            (_staff, "consulter dupliquer modifier mettre_en_pause prolonger"),
        ],
        ids=["lecteur", "redacteur", "publicateur", "superviseur", "staff"],
    )
    def test_offre_actions(self, authenticated_client, test_user, prepare, expected):
        organisme = prepare(test_user)
        OfferDjangoFactory(organisme=organisme, source__type=SourceType.ATS)

        response = authenticated_client.get(_url(organisme.pk))

        [result] = response.json()["results"]
        assert result["offre_actions"] == expected.split()

    def test_draft_offre_actions(self, authenticated_client, test_user):
        organisme = _agent_with(AgentOffreRole.PUBLICATEUR)(test_user)
        OfferDjangoFactory(organisme=organisme, source__type=SourceType.ATS, **DRAFT)

        response = authenticated_client.get(
            _url(organisme.pk, "organisme_offres_brouillons")
        )

        [result] = response.json()["results"]
        assert result["offre_actions"] == [
            "consulter",
            "modifier",
            "dupliquer",
            "publier",
        ]

    @pytest.mark.parametrize(
        "gestion_ats,uploaded_actions",
        [
            (True, "consulter modifier mettre_en_pause prolonger"),
            (False, "consulter"),
            (None, "consulter"),
        ],
        ids=["gestion_ats", "sans_gestion_ats", "non_renseigne"],
    )
    def test_uploaded_offres_actions(
        self, authenticated_client, organisme, gestion_ats, uploaded_actions
    ):
        organisme.gestion_ats = gestion_ats
        organisme.save(update_fields=["gestion_ats"])
        offres = {
            source_type: OfferDjangoFactory(
                organisme=organisme, source__type=source_type
            )
            for source_type in SourceType
        }

        response = authenticated_client.get(_url(organisme.pk))

        actions = {
            offre["uuid"]: offre["offre_actions"]
            for offre in response.json()["results"]
        }
        assert {
            source_type: actions[str(offre.pk)] for source_type, offre in offres.items()
        } == {
            SourceType.ATS: (
                "consulter dupliquer modifier mettre_en_pause prolonger".split()
            ),
            SourceType.API: uploaded_actions.split(),
            SourceType.TALENTSOFT: uploaded_actions.split(),
        }

    @pytest.mark.parametrize("name,params,kwargs", LISTS)
    def test_lists_only_its_status_and_organisme(
        self, authenticated_client, organisme, name, params, kwargs
    ):
        direct = OfferDjangoFactory(organisme=organisme, **kwargs)
        via_talentsoft = OfferDjangoFactory(
            talentsoft_organisme_entity_code=TalentsoftOrganismeDjangoFactory(
                organisme=organisme
            ),
            **kwargs,
        )
        OfferDjangoFactory(organisme=OrganismeDjangoFactory(), **kwargs)
        for other in (PUBLISHED, UNPUBLISHED, ARCHIVED, DRAFT):
            if other != kwargs:
                OfferDjangoFactory(organisme=organisme, **other)

        response = authenticated_client.get(_url(organisme.pk, name), params)

        assert response.status_code == status.HTTP_200_OK
        assert sorted(_uuids(response)) == sorted(
            [str(direct.pk), str(via_talentsoft.pk)]
        )

    @pytest.mark.parametrize("name", ENDPOINTS)
    def test_counts_the_four_tabs(self, authenticated_client, organisme, name):
        for count, tab in enumerate((DRAFT, PUBLISHED, UNPUBLISHED, ARCHIVED), 1):
            for _ in range(count):
                OfferDjangoFactory(organisme=organisme, **tab)
        OfferDjangoFactory(organisme=OrganismeDjangoFactory())

        response = authenticated_client.get(_url(organisme.pk, name))

        assert response.json()["compteurs"] == {
            "brouillon": 1,
            "publiee": 2,
            "depubliee": 3,
            "archivee": 4,
        }

    def test_brouillon_statut_is_invalid(self, authenticated_client, organisme):
        response = authenticated_client.get(_url(organisme.pk), {"statut": "brouillon"})

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert list(response.json()["fields"]) == ["statut"]

    def test_returns_the_offre(self, authenticated_client, organisme):
        offre = OfferDjangoFactory(
            organisme=organisme, updated_at=NOW, reference="REF-1", title="Juriste"
        )
        recrutement = RecrutementDjangoFactory(
            offre=offre, organisme=organisme, agent_link=None
        )
        responsable = RecrutementAgentDjangoFactory(
            recrutement=recrutement, role=AgentRecrutementRole.RESPONSABLE.value
        )
        CandidatureDjangoFactory(etape__recrutement=recrutement)
        RecrutementAgentDjangoFactory(recrutement=recrutement)

        response = authenticated_client.get(_url(organisme.pk))

        [result] = response.json()["results"]
        assert result["uuid"] == str(offre.pk)
        assert result["reference"] == "REF-1"
        assert result["intitule"] == "Juriste"
        assert result["derniere_activite"] == "2026-12-01T00:00:00Z"
        assert result["date_publication"] == "2024-01-15T00:00:00Z"
        assert result["date_fin_publication"] == "2025-01-15T00:00:00Z"
        assert result["date_depublication"] is None
        assert result["motif_depublication"] is None
        assert result["nombre_candidatures"] == 1
        assert [agent["uuid"] for agent in result["responsables"]] == [
            str(responsable.agent_id)
        ]
        assert [lieu["departement"] for lieu in result["localisations"]] == ["75"]

    def test_returns_the_unpublication(self, authenticated_client, organisme):
        OfferDjangoFactory(organisme=organisme, status_changed_at=NOW, **UNPUBLISHED)

        response = authenticated_client.get(_url(organisme.pk), {"statut": "depubliee"})

        [result] = response.json()["results"]
        assert result["date_depublication"] == "2026-12-01T00:00:00Z"
        assert result["motif_depublication"] == "pause"

    def test_offre_without_recrutement(self, authenticated_client, organisme):
        OfferDjangoFactory(organisme=organisme)

        response = authenticated_client.get(_url(organisme.pk))

        [result] = response.json()["results"]
        assert result["responsables"] == []
        assert result["nombre_candidatures"] is None

    @pytest.mark.parametrize(
        "name,params,kwargs,field",
        [
            ("organisme_offres_brouillons", {}, DRAFT, "updated_at"),
            ("organisme_offres", {}, PUBLISHED, "end_publication_date"),
            (
                "organisme_offres",
                {"statut": "depubliee"},
                UNPUBLISHED,
                "status_changed_at",
            ),
            ("organisme_offres", {"statut": "archivee"}, ARCHIVED, "updated_at"),
        ],
    )
    def test_default_sort(
        self, authenticated_client, organisme, name, params, kwargs, field
    ):
        expected = [OfferDjangoFactory(organisme=organisme, **kwargs) for _ in range(2)]
        values = [NOW, NOW + timedelta(days=1)]
        if field != "end_publication_date":
            values.reverse()
        for days, (offre, value) in enumerate(zip(expected, values, strict=True)):
            # Sorting by activity would give the opposite order
            activity = NOW + timedelta(days=days)
            OfferModel.objects.filter(pk=offre.pk).update(
                **{"updated_at": activity, field: value}
            )

        response = authenticated_client.get(_url(organisme.pk, name), params)

        assert _uuids(response) == [str(offre.pk) for offre in expected]

    @pytest.mark.parametrize(
        "sort,field",
        [
            ("reference", "reference"),
            ("date_publication", "publication_date"),
            ("activite", "updated_at"),
            ("fin_publication", "end_publication_date"),
            ("depublication", "status_changed_at"),
        ],
    )
    def test_sort_param(self, authenticated_client, organisme, sort, field):
        offres = []
        for rank in (2, 1, 3):
            value = str(rank) if field == "reference" else NOW + timedelta(days=rank)
            offre = OfferDjangoFactory(organisme=organisme)
            OfferModel.objects.filter(pk=offre.pk).update(**{field: value})
            offres.append(offre)
        second, first, third = offres
        expected = [str(offre.pk) for offre in (first, second, third)]

        response = authenticated_client.get(_url(organisme.pk), {"tri": sort})

        assert _uuids(response) == expected

    @pytest.mark.parametrize("sort", ["fin_publication", "-fin_publication"])
    def test_sort_puts_missing_values_last(self, authenticated_client, organisme, sort):
        missing = OfferDjangoFactory(organisme=organisme, end_publication_date=None)
        dated = OfferDjangoFactory(organisme=organisme)

        response = authenticated_client.get(_url(organisme.pk), {"tri": sort})

        assert _uuids(response) == [str(dated.pk), str(missing.pk)]

    @pytest.mark.parametrize("sort", ["candidatures", "-candidatures"])
    def test_sort_by_candidatures(self, authenticated_client, organisme, sort):
        without_recrutement = OfferDjangoFactory(organisme=organisme)
        without_candidature, with_candidature = (
            RecrutementDjangoFactory(
                offre=OfferDjangoFactory(organisme=organisme), organisme=organisme
            )
            for _ in range(2)
        )
        CandidatureDjangoFactory(etape__recrutement=with_candidature)
        ranked = [(without_candidature.offre, 0), (with_candidature.offre, 1)]
        if sort.startswith("-"):
            ranked.reverse()

        response = authenticated_client.get(_url(organisme.pk), {"tri": sort})

        assert [
            (offre["uuid"], offre["nombre_candidatures"])
            for offre in response.json()["results"]
        ] == [
            *((str(offre.pk), total) for offre, total in ranked),
            (str(without_recrutement.pk), None),
        ]

    def test_drafts_sort_param(self, authenticated_client, organisme):
        first = OfferDjangoFactory(organisme=organisme, reference="A", **DRAFT)
        second = OfferDjangoFactory(organisme=organisme, reference="B", **DRAFT)

        response = authenticated_client.get(
            _url(organisme.pk, "organisme_offres_brouillons"), {"tri": "reference"}
        )

        assert _uuids(response) == [str(first.pk), str(second.pk)]

    def test_limit_param_caps_page_size(self, authenticated_client, organisme):
        for _ in range(OFFRES_COUNT):
            OfferDjangoFactory(organisme=organisme)

        response = authenticated_client.get(
            _url(organisme.pk), {"limit": LIMITED_PAGE_SIZE}
        )

        body = response.json()
        assert body["count"] == OFFRES_COUNT
        assert len(body["results"]) == LIMITED_PAGE_SIZE
        assert body["next"] is not None

    def test_limit_is_bounded(self, authenticated_client, organisme, monkeypatch):
        monkeypatch.setattr(PageNumberLimitPagination, "max_page_size", 1)
        for _ in range(OFFRES_COUNT):
            OfferDjangoFactory(organisme=organisme)

        response = authenticated_client.get(_url(organisme.pk), {"limit": 100})

        assert len(response.json()["results"]) == 1

    @pytest.mark.parametrize(
        "name,kwargs",
        [("organisme_offres_brouillons", DRAFT), ("organisme_offres", PUBLISHED)],
    )
    @pytest.mark.parametrize(
        "prepare", [_superviseur, _agent_without_recrutement], ids=_name
    )
    def test_does_not_trigger_n_plus_one_queries(
        self,
        authenticated_client,
        test_user,
        django_assert_num_queries,
        name,
        kwargs,
        prepare,
    ):
        organisme = prepare(test_user)
        for _ in range(OFFRES_COUNT):
            RecrutementDjangoFactory(
                offre=OfferDjangoFactory(organisme=organisme, **kwargs),
                organisme=organisme,
                agent_link__role=AgentRecrutementRole.RESPONSABLE.value,
            )

        with django_assert_num_queries(EXPECTED_QUERY_COUNT):
            response = authenticated_client.get(_url(organisme.pk, name))

        assert len(response.json()["results"]) == OFFRES_COUNT
