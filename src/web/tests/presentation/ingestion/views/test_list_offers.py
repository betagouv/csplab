from datetime import UTC, datetime, timedelta
from unittest.mock import patch
from urllib.parse import parse_qs, urlparse

import pytest
from django.core.cache import cache
from django.db import DatabaseError
from django.urls import reverse
from referentiel.value_objects.area import GeographicalArea
from referentiel.value_objects.category import Category
from referentiel.value_objects.contract_kind import ContractKind
from referentiel.value_objects.domaine_fonctionnel import DomaineFonctionnel
from referentiel.value_objects.experience_level import ExperienceLevel
from referentiel.value_objects.offer_conditions import Management, WorkingPlace
from referentiel.value_objects.offer_nature import OfferNature
from referentiel.value_objects.verse import Verse
from rest_framework import status

from config.logger_names import LoggerName
from infrastructure.authentication.rejection import AuthRejectionRateThrottle
from infrastructure.django_apps.commons.models import AuditLoginLogModel
from infrastructure.django_apps.referentiel.models.offer import OfferModel
from infrastructure.factories.identite.organisme_django_factory import (
    OrganismeDjangoFactory,
)
from infrastructure.factories.ingestion.talentsoft_organisme_django_factory import (
    TalentsoftOrganismeDjangoFactory,
)
from infrastructure.factories.referentiel.emploi_reference_django_factory import (
    EmploiReferenceDjangoFactory,
)
from infrastructure.factories.referentiel.metier_django_factory import (
    MetierDjangoFactory,
)
from infrastructure.factories.referentiel.offer_django_factory import (
    OfferDjangoFactory,
)

URL = reverse("ingestion:offers_list")
NOW = datetime.now(UTC)
ABROAD = {"region": None, "department": None}

NOMBRE_REQUETES_ATTENDU = (
    1  # view JWT authentication
    + 1  # JWT account's allowed networks
    + 2  # pagination: count + page
    + 1  # prefetch of the offers' localisations
    + 1  # ApiRequestLoggerMiddleware re-decodes the JWT to log the request
    + 2  # logging: DJ tries an UPDATE (manually-assigned pk) then falls back to INSERT
)


def test_unauthenticated_access(api_client):
    response = api_client.get(URL)
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert "Clear-Site-Data" not in response


def test_authenticated_access(jwt_client):
    response = jwt_client.get(URL)
    assert response.status_code == status.HTTP_200_OK


def test_logged_user_access_without_token_is_rejected(api_client, test_user):
    api_client.force_login(test_user)
    response = api_client.get(URL)
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_invalid_api_key_returns_401(api_client):
    api_client.credentials(HTTP_AUTHORIZATION="Api-Key wrong-key")
    response = api_client.get(URL)
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@patch.object(
    AuthRejectionRateThrottle, "THROTTLE_RATES", {"auth_rejection": "1/minute"}
)
def test_repeated_invalid_api_key_is_throttled(api_client, db):
    cache.clear()
    api_client.credentials(
        HTTP_AUTHORIZATION="Api-Key wrong-key", HTTP_X_REAL_IP="10.0.0.1"
    )
    assert api_client.get(URL).status_code == status.HTTP_401_UNAUTHORIZED

    response = api_client.get(URL)

    assert response.status_code == status.HTTP_429_TOO_MANY_REQUESTS
    assert AuditLoginLogModel.objects.count() == 1


def test_api_key_authentication_access(api_key_client):
    response = api_key_client.get(URL)
    assert response.status_code == status.HTTP_200_OK


def test_non_ascii_api_key_is_rejected(db, api_client):
    api_client.credentials(HTTP_AUTHORIZATION="Api-Key clé-ingestion")

    response = api_client.get(URL)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_post_not_allowed(jwt_client):
    response = jwt_client.post(URL)
    assert response.status_code == status.HTTP_405_METHOD_NOT_ALLOWED


def test_empty_result(jwt_client):
    response = jwt_client.get(URL)

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {
        "count": 0,
        "next": None,
        "previous": None,
        "results": [],
    }


def test_archived_offers(jwt_client):
    offer = OfferDjangoFactory(archived_at=datetime(2024, 3, 1, 12, 30, tzinfo=UTC))
    OfferDjangoFactory()

    response = jwt_client.get(URL, {"actif": False})

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert [result["reference"] for result in data["results"]] == [offer.reference]
    assert data["results"][0]["date_archivage"] == "2024-03-01T12:30:00Z"


@pytest.mark.parametrize(
    ("params", "matching", "other"),
    [
        pytest.param({}, {}, {"archived_at": NOW}, id="actif"),
        pytest.param(
            {"categorie": "A,B"},
            {"categories": [Category.B.value]},
            {"categories": [Category.C.value]},
            id="categorie",
        ),
        pytest.param(
            {"versant": "FPE,FPT"},
            {"verse": Verse.FPT.value},
            {"verse": Verse.FPH.value},
            id="versant",
        ),
        pytest.param(
            {"nature_offre": "CONTRACTUEL,TERRITORIAL"},
            {"offer_nature": OfferNature.TERRITORIAL.value},
            {"offer_nature": OfferNature.TITULAIRE_CONTRACTUEL.value},
            id="nature_offre",
        ),
        pytest.param(
            {"niveau_experience": "DEBUTANT,EXPERT"},
            {"criteria": {"experience": ExperienceLevel.EXPERT.name}},
            {"criteria": {"experience": ExperienceLevel.CONFIRME.name}},
            id="niveau_experience",
        ),
        pytest.param(
            {"management": "AVEC"},
            {"conditions": {"management": Management.AVEC.name}},
            {"conditions": {"management": Management.SANS.name}},
            id="management",
        ),
        pytest.param(
            {"lieu_de_travail": "SUR_SITE,TELETRAVAIL"},
            {"conditions": {"lieu_de_travail": WorkingPlace.TELETRAVAIL.name}},
            {"conditions": {"lieu_de_travail": WorkingPlace.NON_DEFINI.name}},
            id="lieu_de_travail",
        ),
        pytest.param(
            {"region": "11,84"},
            {"region": "84", "department": "69"},
            {"region": "28", "department": "14"},
            id="region",
        ),
        pytest.param(
            {"departement": "75,69"},
            {"region": "84", "department": "69"},
            {"region": "28", "department": "14"},
            id="departement",
        ),
        pytest.param(
            {"pays": "fra,bel"},
            {"country": "BEL", **ABROAD},
            {"country": "DEU", **ABROAD},
            id="pays",
        ),
        pytest.param(
            {"pays": "XKX"},
            {"country": "XKX", **ABROAD},
            {"country": "SRB", **ABROAD},
            id="pays_kosovo",
        ),
        pytest.param(
            {"zone": "EUROPE,AFRIQUE"},
            {"area": GeographicalArea.AFRIQUE.value, "country": "SEN", **ABROAD},
            {"area": GeographicalArea.ASIE.value, "country": "JPN", **ABROAD},
            id="zone",
        ),
        pytest.param(
            {"domaine": "NUM,ACH"},
            {"functional_area_code": DomaineFonctionnel.ACHAT.value},
            {"functional_area_code": DomaineFonctionnel.AGRICULTURE.value},
            id="domaine",
        ),
        pytest.param(
            {"mots_cles": "développeur"},
            {"title": "Développeur Python"},
            {"title": "Comptable"},
            id="mots_cles",
        ),
        pytest.param(
            {"debut_publication": "-7"},
            {"publication_date": NOW - timedelta(days=1)},
            {"publication_date": NOW - timedelta(days=30)},
            id="debut_publication",
        ),
        pytest.param(
            {"latitude": "48.8566", "longitude": "2.3522", "radius": "10"},
            {"latitude": 48.8606, "longitude": 2.3376},
            {"latitude": 45.7640, "longitude": 4.8357},
            id="geo",
        ),
    ],
)
def test_filter_returns_only_matching_offers(jwt_client, params, matching, other):
    offer = OfferDjangoFactory(**matching)
    OfferDjangoFactory(**other)

    response = jwt_client.get(URL, params)

    assert response.status_code == status.HTTP_200_OK
    references = [result["reference"] for result in response.json()["results"]]
    assert references == [offer.reference]


def test_organisation_filter_accepts_multiple_values(jwt_client):
    first = TalentsoftOrganismeDjangoFactory()
    second = TalentsoftOrganismeDjangoFactory()
    OfferDjangoFactory(reference="REF-1", talentsoft_organisme_entity_code=first)
    OfferDjangoFactory(reference="REF-2", talentsoft_organisme_entity_code=second)
    OfferDjangoFactory(
        reference="REF-AUTRE",
        talentsoft_organisme_entity_code=TalentsoftOrganismeDjangoFactory(),
    )

    response = jwt_client.get(
        URL,
        [("organisation", first.entity_code), ("organisation", second.entity_code)],
    )

    assert response.status_code == status.HTTP_200_OK
    references = {result["reference"] for result in response.json()["results"]}
    assert references == {"REF-1", "REF-2"}


@pytest.mark.parametrize(
    "params",
    [{"external_id_contains": "123"}, {"mots_cles": ""}],
    ids=["unknown_param", "blank_keywords"],
)
def test_ignored_params_return_all_offers(jwt_client, params):
    offers = OfferDjangoFactory.create_batch(2, title="Comptable")

    response = jwt_client.get(URL, params)

    assert response.status_code == status.HTTP_200_OK
    references = {result["reference"] for result in response.json()["results"]}
    assert references == {offer.reference for offer in offers}


def test_invalid_category_returns_400(jwt_client):
    response = jwt_client.get(URL, {"categorie": "INVALID"})

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.json()["error"].startswith("categorie : ")
    assert "INVALID" in response.json()["error"]
    assert "A, APLUS, B, C" in response.json()["error"]


def test_invalid_verse_returns_400(jwt_client):
    response = jwt_client.get(URL, {"versant": "INVALID"})

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "INVALID" in response.json()["error"]
    assert "FPE, FPH, FPT" in response.json()["error"]


def test_invalid_offer_nature_returns_400(jwt_client):
    response = jwt_client.get(URL, {"nature_offre": "INVALID"})

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "INVALID" in response.json()["error"]
    assert "CONTRACTUEL, TERRITORIAL, TITULAIRE_CONTRACTUEL" in response.json()["error"]


def test_invalid_experience_level_returns_400(jwt_client):
    response = jwt_client.get(URL, {"niveau_experience": "INVALID"})

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "INVALID" in response.json()["error"]
    assert "CONFIRME, DEBUTANT, EXPERT" in response.json()["error"]


def test_invalid_management_returns_400(jwt_client):
    response = jwt_client.get(URL, {"management": "INVALID"})

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "INVALID" in response.json()["error"]
    assert "AVEC, SANS" in response.json()["error"]


def test_invalid_working_place_returns_400(jwt_client):
    response = jwt_client.get(URL, {"lieu_de_travail": "INVALID"})

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "INVALID" in response.json()["error"]
    assert "NON_DEFINI, SUR_SITE, TELETRAVAIL" in response.json()["error"]


def test_invalid_region_returns_400(jwt_client):
    response = jwt_client.get(URL, {"region": "INVALID"})

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "INVALID" in response.json()["error"]


def test_invalid_departement_returns_400(jwt_client):
    response = jwt_client.get(URL, {"departement": "INVALID"})

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "INVALID" in response.json()["error"]


def test_invalid_pays_returns_400(jwt_client):
    response = jwt_client.get(URL, {"pays": "INVALID"})

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "INVALID" in response.json()["error"]


def test_invalid_zone_returns_400(jwt_client):
    response = jwt_client.get(URL, {"zone": "INVALID"})

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "INVALID" in response.json()["error"]


def test_invalid_domaine_returns_400(jwt_client):
    response = jwt_client.get(URL, {"domaine": "INVALID"})

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "INVALID" in response.json()["error"]


def test_positive_debut_publication_returns_400(jwt_client):
    response = jwt_client.get(URL, {"debut_publication": "7"})

    assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.parametrize(
    "params",
    [
        {"latitude": "48.8566"},
        {"longitude": "2.3522"},
        {"radius": "10"},
        {"latitude": "48.8566", "longitude": "2.3522"},
        {"latitude": "48.8566", "radius": "10"},
        {"longitude": "2.3522", "radius": "10"},
    ],
)
def test_partial_geo_filter_returns_400(jwt_client, params):
    response = jwt_client.get(URL, params)

    assert response.status_code == status.HTTP_400_BAD_REQUEST


def test_radius_below_one_returns_400(jwt_client):
    response = jwt_client.get(
        URL, {"latitude": "48.8566", "longitude": "2.3522", "radius": "0"}
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST


def test_non_integer_radius_returns_400(jwt_client):
    response = jwt_client.get(
        URL, {"latitude": "48.8566", "longitude": "2.3522", "radius": "10.5"}
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.parametrize(
    "params",
    [
        {"latitude": "-91", "longitude": "2.3522", "radius": "10"},
        {"latitude": "48.8566", "longitude": "181", "radius": "10"},
    ],
)
def test_out_of_range_lat_lon_returns_400(jwt_client, params):
    response = jwt_client.get(URL, params)

    assert response.status_code == status.HTTP_400_BAD_REQUEST


def test_returns_error_500(jwt_client, caplog):
    with patch.object(
        OfferModel.objects, "filtered", side_effect=DatabaseError("db error")
    ):
        response = jwt_client.get(URL)

    assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
    [record] = [r for r in caplog.records if r.name == LoggerName.INGESTION.value]
    assert record.getMessage() == "OffersListView: unexpected error"
    assert record.exc_info[0] is DatabaseError


def test_pagination_page_arg(jwt_client):
    offers = OfferDjangoFactory.create_batch(5)

    response = jwt_client.get(URL, {"page": 2, "taille": 2, "dummy": "arg", "actif": 1})

    assert response.status_code == status.HTTP_200_OK
    data = response.json()

    assert data["count"] == len(offers)
    assert len(data["results"]) == 2  # noqa

    parsed_previous = urlparse(data["previous"])
    assert parsed_previous.path == URL
    assert parse_qs(parsed_previous.query) == {
        "dummy": ["arg"],
        "actif": ["1"],
        "taille": ["2"],
    }

    parsed_next = urlparse(data["next"])
    assert parsed_next.path == URL
    assert parse_qs(parsed_next.query) == {
        "page": ["3"],
        "dummy": ["arg"],
        "actif": ["1"],
        "taille": ["2"],
    }


def test_pagination_out_of_bounds_returns_404(jwt_client):
    OfferDjangoFactory.create_batch(3)

    response = jwt_client.get(URL, {"page": 3, "taille": 2})

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert "detail" in response.json()


@pytest.mark.parametrize("page", ["0", "-1", "abc"])
def test_pagination_invalid_page_returns_404(jwt_client, page):
    response = jwt_client.get(URL, {"page": page})

    assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.parametrize("taille", ["0", "-5", "abc"])
def test_pagination_invalid_taille_falls_back_to_default(jwt_client, taille):
    OfferDjangoFactory.create_batch(3)

    response = jwt_client.get(URL, {"taille": taille})

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()["results"]) == 3  # noqa


def test_pagination_taille_is_capped(jwt_client):
    OfferDjangoFactory.create_batch(3)

    response = jwt_client.get(URL, {"taille": 1_000_000, "page": 1})

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()["results"]) == 3  # noqa


class TestOffersListViewDbVerified:
    def test_response_matches_db_record_field_by_field(self, jwt_client):
        offer = OfferDjangoFactory(
            offer_nature=OfferNature.TERRITORIAL.value,
            offer_url="https://example.org/offre",
        )

        response = jwt_client.get(URL)

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["count"] == 1
        assert data["results"] == [
            {
                "reference": offer.reference,
                "source_id": str(offer.source_id),
                "titre": offer.title,
                "organisation": offer.organization,
                "organisation_siret": None,
                "versant": offer.verse,
                "categories": offer.categories,
                "nature_offre": offer.offer_nature,
                "type_contrat": None,
                "vacance_poste": None,
                "nombre_postes": 1,
                "profession": {
                    "referentiel": None,
                    "domaine": None,
                    "metier": None,
                    "metier_libelle": None,
                },
                "url_offre": offer.offer_url,
                "gestion_ats": False,
                "localisation": [
                    {
                        "zone_geographique": "EU",
                        "pays": "FRA",
                        "region": "11",
                        "departement": "75",
                        "localisation_label": None,
                        "latitude": None,
                        "longitude": None,
                    }
                ],
                "debut_publication": "2024-01-15T00:00:00Z",
                "fin_publication": "2025-01-15T00:00:00Z",
                "debut_contrat": "2024-12-31T00:00:00Z",
                "fin_candidature": None,
                "debut_vacance_poste": None,
                "date_archivage": None,
                "conditions": None,
            }
        ]

    def test_returns_the_computed_fields_of_the_offer(self, jwt_client):
        organisme = OrganismeDjangoFactory()
        emploi_reference = EmploiReferenceDjangoFactory()
        metier = MetierDjangoFactory(
            offer_family_code=emploi_reference.code, emploi_reference=emploi_reference
        )
        offer = OfferDjangoFactory(
            organisme=organisme,
            code_emploi_csp=metier.offer_family_code,
            job_family_referential=metier.job_family_referential,
            functional_area_code=metier.domaine_fonctionnel_code,
            contract_kind=ContractKind.CDD_CDI.name,
            job_vacancy="VACANT",
            position_count=3,
        )

        response = jwt_client.get(URL)

        assert response.status_code == status.HTTP_200_OK
        (result,) = response.json()["results"]
        assert result["organisation_siret"] == organisme.siret
        assert result["type_contrat"] == ContractKind.CDD_CDI.value
        assert result["vacance_poste"] == "VACANT"
        assert result["nombre_postes"] == offer.position_count
        assert result["profession"] == {
            "referentiel": "RMFPv2",
            "domaine": metier.domaine_fonctionnel_code,
            "metier": metier.offer_family_code,
            "metier_libelle": emploi_reference.label,
        }

    def test_organisation_filter_includes_child_organizations(self, jwt_client):
        parent = TalentsoftOrganismeDjangoFactory(has_children=True)
        child_b = TalentsoftOrganismeDjangoFactory(parent_code=parent.code)
        child_c = TalentsoftOrganismeDjangoFactory(parent_code=parent.code)
        OfferDjangoFactory(reference="REF-A", talentsoft_organisme_entity_code=parent)
        OfferDjangoFactory(reference="REF-B", talentsoft_organisme_entity_code=child_b)
        OfferDjangoFactory(reference="REF-C", talentsoft_organisme_entity_code=child_c)
        OfferDjangoFactory(
            reference="REF-AUTRE",
            talentsoft_organisme_entity_code=TalentsoftOrganismeDjangoFactory(),
        )

        response = jwt_client.get(URL, {"organisation": parent.entity_code})

        assert response.status_code == status.HTTP_200_OK
        references = {offer["reference"] for offer in response.json()["results"]}
        assert references == {"REF-A", "REF-B", "REF-C"}

    def test_does_not_trigger_n_plus_one_queries(
        self, jwt_client, django_assert_num_queries
    ):
        OfferDjangoFactory.create_batch(5)

        with django_assert_num_queries(NOMBRE_REQUETES_ATTENDU):
            response = jwt_client.get(URL)

        assert response.status_code == status.HTTP_200_OK


class TestOffersListViewFieldsMask:
    def test_returns_the_requested_fields(self, jwt_client):
        offer = OfferDjangoFactory(
            criteria={"experience": "CONFIRME", "diplome": "Master"}
        )

        response = jwt_client.get(
            URL,
            headers={
                "X-Fields": "reference, localisation{departement}, criteres{experience}"
            },
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.json()["results"] == [
            {
                "reference": offer.reference,
                "localisation": [{"departement": "75"}],
                "criteres": {"experience": "CONFIRME"},
            }
        ]

    def test_star_returns_every_exposed_field(self, jwt_client):
        OfferDjangoFactory(contacts=[{"role": "principal", "texte": "", "emails": []}])

        response = jwt_client.get(URL, headers={"X-Fields": "*"})

        assert response.status_code == status.HTTP_200_OK
        (result,) = response.json()["results"]
        assert list(result) == [
            "reference",
            "source_id",
            "titre",
            "titre_long",
            "organisation",
            "organisation_siret",
            "employeur",
            "profil",
            "mission",
            "complements",
            "conditions_exercice",
            "descriptif_service",
            "versant",
            "categories",
            "nature_offre",
            "type_contrat",
            "vacance_poste",
            "nombre_postes",
            "profession",
            "url_offre",
            "url_candidature",
            "gestion_ats",
            "localisation",
            "criteres",
            "conditions",
            "debut_publication",
            "fin_publication",
            "debut_contrat",
            "fin_candidature",
            "debut_vacance_poste",
            "date_archivage",
            "date_creation",
            "date_mise_a_jour",
        ]

    @pytest.mark.parametrize(
        ("fields", "refused"),
        [
            ("reference,inconnu", "inconnu"),
            ("contacts", "contacts"),
            ("email_candidature", "email_candidature"),
            ("localisation{ville}", "localisation.ville"),
            ("titre{x}", "titre.x"),
        ],
    )
    def test_refuses_an_unknown_or_excluded_field(self, jwt_client, fields, refused):
        response = jwt_client.get(URL, headers={"X-Fields": fields})

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert refused in response.json()["error"]

    @pytest.mark.parametrize(
        "fields",
        [
            "",
            "reference,",
            "localisation{pays",
            "reference,localisation{pays",
            "a}b",
            "titre{}",
            "a{" * 1000,
        ],
    )
    def test_refuses_an_invalid_syntax(self, jwt_client, fields):
        response = jwt_client.get(URL, headers={"X-Fields": fields})

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_does_not_load_the_fields_left_out(
        self, jwt_client, django_assert_num_queries
    ):
        OfferDjangoFactory.create_batch(3)

        with django_assert_num_queries(NOMBRE_REQUETES_ATTENDU - 1) as queries:
            response = jwt_client.get(URL, headers={"X-Fields": "reference,titre"})

        assert response.status_code == status.HTTP_200_OK
        page_query = next(
            query["sql"]
            for query in queries.captured_queries
            if 'FROM "offers"' in query["sql"] and "LIMIT" in query["sql"]
        )
        assert '"offers"."title"' in page_query
        assert '"offers"."mission"' not in page_query
        assert '"offers"."contacts"' not in page_query


def test_returns_the_salaries_by_default(jwt_client):
    OfferDjangoFactory(
        conditions={"salaire_titulaire": "Grille", "temps_travail": "TEMPS_PLEIN"}
    )

    response = jwt_client.get(URL)

    assert response.json()["results"][0]["conditions"] == {
        "salaire_titulaire": "Grille"
    }
