from datetime import UTC, datetime, timedelta
from unittest.mock import patch

import pytest
from django.urls import reverse
from pydantic import HttpUrl
from referentiel.value_objects.area import GeographicalArea
from referentiel.value_objects.category import Category
from referentiel.value_objects.domaine_fonctionnel import DomaineFonctionnel
from referentiel.value_objects.experience_level import ExperienceLevel
from referentiel.value_objects.offer_conditions import Management, WorkingPlace
from referentiel.value_objects.offer_nature import OfferNature
from referentiel.value_objects.verse import Verse
from rest_framework import status

from infrastructure.django_apps.referentiel.models.offer import OfferModel
from infrastructure.factories.ingestion.talentsoft_organisme_django_factory import (
    TalentsoftOrganismeDjangoFactory,
)
from infrastructure.factories.referentiel.offer_django_factory import (
    OfferDjangoFactory,
)
from presentation.ingestion.serializers import (
    FakeTsCodedObjectSerializer,
    FakeTsOfferSummarySerializer,
)
from tests.utils.openapi_test_utils import assert_matches_openapi_schema

URL = reverse("ingestion_fake_ts:offer_summaries")
NOW = datetime.now(UTC)
ABROAD = {"region": None, "department": None}
CAEN_LATITUDE = 49.18

NOMBRE_REQUETES_ATTENDU = (
    1  # view JWT authentication
    + 1  # JWT account's allowed networks
    + 2  # pagination: count + slice
    + 1  # prefetch of the offers' localisations
    + 1  # ApiRequestLoggerMiddleware re-decodes the JWT to log the request
    + 2  # logging: DJ tries an UPDATE (manually-assigned pk) then falls back to INSERT
)


def _references(response) -> set[str]:
    return {offer["reference"] for offer in response.json()["data"]}


def test_unauthenticated_access(api_client):
    response = api_client.get(URL)
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_valid_api_key_no_longer_grants_access(api_key_client):
    response = api_key_client.get(URL)
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_post_not_allowed(jwt_client):
    response = jwt_client.post(URL)
    assert response.status_code == status.HTTP_405_METHOD_NOT_ALLOWED


def test_empty_result(jwt_client):
    response = jwt_client.get(URL)

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {
        "data": [],
        "_pagination": {
            "start": 0,
            "count": 0,
            "total": 0,
            "resultsPerPage": 100,
            "hasMore": False,
        },
    }


def test_response_matches_db_record_field_by_field(jwt_client):
    OfferDjangoFactory(
        reference="REF-E2E-SUMMARY-1",
        title="Développeur Backend",
        profile="Profil recherché",
        mission="Mission du poste",
        organization="Ministère Test",
        categories=[Category.A],
        offer_nature=OfferNature.TERRITORIAL,
        offer_url=HttpUrl("https://exemple.gouv.fr/offres/e2e-1"),
        country="FRA",
        region="11",
        department="75",
        location_label="Paris",
        latitude=48.8566,
        longitude=2.3522,
        publication_date=datetime(2024, 3, 1, 9, 0, tzinfo=UTC),
        beginning_date=datetime(2024, 6, 1, tzinfo=UTC),
        conditions={"duree_contrat": "36 mois"},
        job_vacancy="VACANT",
    )

    response = jwt_client.get(URL)

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {
        "data": [
            {
                "reference": "REF-E2E-SUMMARY-1",
                "isTopOffer": False,
                "title": "Développeur Backend",
                "location": "Paris",
                "modificationDate": "2024-03-01T09:00:00",
                "contractType": {
                    "code": None,
                    "clientCode": "TERRITORIAL",
                    "label": "TERRITORIAL",
                    "active": True,
                    "parentCode": None,
                    "type": "contractType",
                    "parentType": "",
                    "hasChildren": False,
                },
                "offerFamilyCategory": {
                    "code": None,
                    "clientCode": "A",
                    "label": "A",
                    "active": True,
                    "parentCode": None,
                    "type": "offerFamilyCategory",
                    "parentType": "",
                    "hasChildren": False,
                },
                "organisationName": "Ministère Test",
                "organisationDescription": None,
                "organisationLogoUrl": None,
                "contractDuration": "36 mois",
                "contractTypeCountry": None,
                "description1": "Mission du poste",
                "description2": "Profil recherché",
                "description1Formatted": "<p>Mission du poste</p>",
                "description2Formatted": "<p>Profil recherché</p>",
                "salaryRange": {
                    "code": None,
                    "clientCode": "FPE",
                    "label": "Fonction publique de l'État",
                    "active": True,
                    "parentCode": None,
                    "type": "salaryRange",
                    "parentType": "",
                    "hasChildren": False,
                },
                "geographicalLocation": [
                    {
                        "code": None,
                        "clientCode": "EUROPE",
                        "label": "Europe",
                        "active": True,
                        "parentCode": None,
                        "type": "geographicalLocation",
                        "parentType": "",
                        "hasChildren": False,
                    }
                ],
                "country": [
                    {
                        "code": None,
                        "clientCode": "FRA",
                        "label": "France",
                        "active": True,
                        "parentCode": None,
                        "type": "country",
                        "parentType": "",
                        "hasChildren": False,
                    }
                ],
                "region": [
                    {
                        "code": None,
                        "clientCode": "11",
                        "label": "Île-de-France",
                        "active": True,
                        "parentCode": None,
                        "type": "region",
                        "parentType": "",
                        "hasChildren": False,
                    }
                ],
                "department": [
                    {
                        "code": None,
                        "clientCode": "75",
                        "label": "Paris",
                        "active": True,
                        "parentCode": None,
                        "type": "department",
                        "parentType": "",
                        "hasChildren": False,
                    }
                ],
                "latitude": 48.8566,
                "longitude": 2.3522,
                "professionalCategory": {
                    "code": None,
                    "clientCode": "STATUT01",
                    "label": "Poste vacant",
                    "active": True,
                    "parentCode": None,
                    "type": "professionalCategory",
                    "parentType": "",
                    "hasChildren": False,
                },
                "_links": [],
                "offerUrl": "https://exemple.gouv.fr/offres/e2e-1",
                "_format": None,
                "_metadata": None,
                "urlRedirectionEmployee": None,
                "urlRedirectionApplicant": None,
                "startPublicationDate": "2024-03-01T09:00:00",
                "beginningDate": "2024-06-01T00:00:00",
                "locations": [],
            }
        ],
        "_pagination": {
            "start": 0,
            "count": 1,
            "total": 1,
            "resultsPerPage": 100,
            "hasMore": False,
        },
    }


def test_lists_each_distinct_localisation_value(jwt_client):
    OfferDjangoFactory(
        localisations=[
            {
                "area": "EU",
                "country": "FRA",
                "region": "28",
                "department": "14",
                "latitude": CAEN_LATITUDE,
            },
            {"area": "EU", "country": "FRA", "region": "28", "department": "50"},
            {"area": "EU", "country": "DEU", "label": "Berlin", **ABROAD},
            {"area": "AM", "country": "FRA", "region": "01", "department": "971"},
        ]
    )

    result = jwt_client.get(URL).json()["data"][0]

    assert [
        (area["clientCode"], area["label"], area["type"])
        for area in result["geographicalLocation"]
    ] == [
        ("EUROPE", "Europe", "geographicalLocation"),
        ("AMERIQUE", "Amérique", "geographicalLocation"),
    ]
    assert [c["clientCode"] for c in result["country"]] == ["FRA", "DEU"]
    assert [r["clientCode"] for r in result["region"]] == ["28", "01"]
    assert [d["clientCode"] for d in result["department"]] == ["14", "50", "971"]
    assert result["latitude"] == CAEN_LATITUDE


def test_offer_abroad_has_a_country_but_no_region_nor_department(jwt_client):
    OfferDjangoFactory(area=GeographicalArea.EUROPE.value, country="DEU", **ABROAD)

    result = jwt_client.get(URL).json()["data"][0]

    assert result["geographicalLocation"][0]["clientCode"] == "EUROPE"
    assert result["country"][0]["clientCode"] == "DEU"
    assert result["region"] == []
    assert result["department"] == []


def test_offer_in_kosovo_is_filtered_and_labelled(jwt_client):
    OfferDjangoFactory(area=GeographicalArea.EUROPE.value, country="XKX", **ABROAD)
    OfferDjangoFactory(area=GeographicalArea.EUROPE.value, country="SRB", **ABROAD)

    data = jwt_client.get(URL, {"country": "XKX"}).json()["data"]

    assert [
        (country["clientCode"], country["label"])
        for offer in data
        for country in offer["country"]
    ] == [("XKX", "Kosovo")]


def test_response_matches_openapi_schema(jwt_client):
    OfferDjangoFactory(offer_nature=OfferNature.TERRITORIAL.value)

    response = jwt_client.get(URL)

    assert_matches_openapi_schema(
        response.json(), "/api/fake-ts/offersummaries", method="get"
    )


def test_response_has_no_undeclared_fields(jwt_client):
    OfferDjangoFactory(offer_nature=OfferNature.TERRITORIAL.value)

    result = jwt_client.get(URL).json()["data"][0]

    coded_object_fields = set(FakeTsCodedObjectSerializer().fields.keys())
    assert set(result.keys()) == set(FakeTsOfferSummarySerializer().fields.keys())
    assert set(result["contractType"].keys()) == coded_object_fields
    assert set(result["offerFamilyCategory"].keys()) == coded_object_fields
    assert set(result["country"][0].keys()) == coded_object_fields


def test_organisation_description_comes_from_talentsoft_organisme(jwt_client):
    OfferDjangoFactory(
        reference="REF-AVEC-ORGANISME",
        employer="Présentation de l'employeur",
        talentsoft_organisme_entity_code=TalentsoftOrganismeDjangoFactory(
            description="Description de la commune"
        ),
    )
    OfferDjangoFactory(
        reference="REF-SANS-ORGANISME",
        employer="Présentation de l'employeur",
    )

    response = jwt_client.get(URL)

    assert response.status_code == status.HTTP_200_OK
    descriptions = {
        offer["reference"]: offer["organisationDescription"]
        for offer in response.json()["data"]
    }
    assert descriptions == {
        "REF-AVEC-ORGANISME": "Description de la commune",
        "REF-SANS-ORGANISME": None,
    }


def test_does_not_trigger_n_plus_one_queries(jwt_client, django_assert_num_queries):
    for organisme in TalentsoftOrganismeDjangoFactory.create_batch(5):
        OfferDjangoFactory(talentsoft_organisme_entity_code=organisme)

    with django_assert_num_queries(NOMBRE_REQUETES_ATTENDU):
        response = jwt_client.get(URL)

    assert response.status_code == status.HTTP_200_OK


def test_paginates_with_start_and_count(jwt_client):
    OfferDjangoFactory(reference="REF-1", updated_at=NOW)
    OfferDjangoFactory(reference="REF-2", updated_at=NOW - timedelta(days=1))
    OfferDjangoFactory(reference="REF-3", updated_at=NOW - timedelta(days=2))

    response = jwt_client.get(URL, {"start": 1, "count": 1})

    assert response.status_code == status.HTTP_200_OK
    assert _references(response) == {"REF-2"}
    assert response.json()["_pagination"] == {
        "start": 1,
        "count": 1,
        "total": 3,
        "resultsPerPage": 1,
        "hasMore": True,
    }


@pytest.mark.parametrize(
    ("params", "matching", "other"),
    [
        pytest.param({}, {}, {"archived_at": NOW}, id="active"),
        pytest.param(
            {"category": "A,B"},
            {"categories": [Category.B.value]},
            {"categories": [Category.C.value]},
            id="category",
        ),
        pytest.param(
            {"verse": "FPE,FPT"},
            {"verse": Verse.FPT.value},
            {"verse": Verse.FPH.value},
            id="verse",
        ),
        pytest.param(
            {"contractType": "CONTRACTUEL,TERRITORIAL"},
            {"offer_nature": OfferNature.TERRITORIAL.value},
            {"offer_nature": OfferNature.TITULAIRE_CONTRACTUEL.value},
            id="contractType",
        ),
        pytest.param(
            {"experienceLevel": "DEBUTANT,EXPERT"},
            {"criteria": {"experience": ExperienceLevel.EXPERT.name}},
            {"criteria": {"experience": ExperienceLevel.CONFIRME.name}},
            id="experienceLevel",
        ),
        pytest.param(
            {"management": "AVEC"},
            {"conditions": {"management": Management.AVEC.name}},
            {"conditions": {"management": Management.SANS.name}},
            id="management",
        ),
        pytest.param(
            {"workingPlace": "SUR_SITE,TELETRAVAIL"},
            {"conditions": {"lieu_de_travail": WorkingPlace.TELETRAVAIL.name}},
            {"conditions": {"lieu_de_travail": WorkingPlace.NON_DEFINI.name}},
            id="workingPlace",
        ),
        pytest.param(
            {"region": "11,84"},
            {"region": "84", "department": "69"},
            {"region": "28", "department": "14"},
            id="region",
        ),
        pytest.param(
            {"department": "75,69"},
            {"region": "84", "department": "69"},
            {"region": "28", "department": "14"},
            id="department",
        ),
        pytest.param(
            {"country": "fra,bel"},
            {"country": "BEL", **ABROAD},
            {"country": "DEU", **ABROAD},
            id="country",
        ),
        pytest.param(
            {"area": "EUROPE,AFRIQUE"},
            {"area": GeographicalArea.AFRIQUE.value, "country": "SEN", **ABROAD},
            {"area": GeographicalArea.ASIE.value, "country": "JPN", **ABROAD},
            id="area",
        ),
        pytest.param(
            {"domain": "NUM,ACH"},
            {"functional_area_code": DomaineFonctionnel.ACHAT.value},
            {"functional_area_code": DomaineFonctionnel.AGRICULTURE.value},
            id="domain",
        ),
        pytest.param(
            {"keywords": "développeur"},
            {"title": "Développeur Python"},
            {"title": "Comptable"},
            id="keywords",
        ),
        pytest.param(
            {"publicationDate": "-7"},
            {"publication_date": NOW - timedelta(days=1)},
            {"publication_date": NOW - timedelta(days=30)},
            id="publicationDate",
        ),
        pytest.param(
            {"latitude": "48.8566", "longitude": "2.3522", "radius": "10"},
            {"latitude": 48.8606, "longitude": 2.3376},
            {"latitude": 45.7640, "longitude": 4.8357},
            id="geo",
        ),
        pytest.param(
            {"category": "B"},
            {"categories": [Category.B.value]},
            {"categories": [Category.B.value], "archived_at": NOW},
            id="category_and_active",
        ),
        pytest.param(
            {"category": "B", "verse": "FPT"},
            {"categories": [Category.B.value], "verse": Verse.FPT.value},
            {"categories": [Category.C.value], "verse": Verse.FPT.value},
            id="category_and_verse",
        ),
    ],
)
def test_filter_returns_only_matching_offers(jwt_client, params, matching, other):
    offer = OfferDjangoFactory(**matching)
    OfferDjangoFactory(**other)

    response = jwt_client.get(URL, params)

    assert response.status_code == status.HTTP_200_OK
    assert _references(response) == {offer.reference}


def test_organization_filter_accepts_multiple_values_and_children(jwt_client):
    parent = TalentsoftOrganismeDjangoFactory(has_children=True)
    child = TalentsoftOrganismeDjangoFactory(parent_code=parent.code)
    other = TalentsoftOrganismeDjangoFactory()
    OfferDjangoFactory(reference="REF-PARENT", talentsoft_organisme_entity_code=parent)
    OfferDjangoFactory(reference="REF-CHILD", talentsoft_organisme_entity_code=child)
    OfferDjangoFactory(reference="REF-OTHER", talentsoft_organisme_entity_code=other)
    OfferDjangoFactory(
        reference="REF-AUTRE",
        talentsoft_organisme_entity_code=TalentsoftOrganismeDjangoFactory(),
    )

    response = jwt_client.get(
        URL, [("organization", parent.entity_code), ("organization", other.entity_code)]
    )

    assert response.status_code == status.HTTP_200_OK
    assert _references(response) == {"REF-PARENT", "REF-CHILD", "REF-OTHER"}


def test_blank_keywords_is_treated_as_not_provided(jwt_client):
    offers = OfferDjangoFactory.create_batch(2)

    response = jwt_client.get(URL, {"keywords": ""})

    assert response.status_code == status.HTTP_200_OK
    assert _references(response) == {offer.reference for offer in offers}


def test_unexpected_error_returns_500(jwt_client):
    with patch.object(
        OfferModel.objects, "filtered", side_effect=Exception("db error")
    ):
        response = jwt_client.get(URL)

    assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
    assert response.json() == {"error": "Unexpected error"}


def test_invalid_category_returns_400(jwt_client):
    response = jwt_client.get(URL, {"category": "INVALID"})

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.json()["error"].startswith("category : ")
    assert "INVALID" in response.json()["error"]
    assert "A, APLUS, B, C" in response.json()["error"]


def test_invalid_verse_returns_400(jwt_client):
    response = jwt_client.get(URL, {"verse": "INVALID"})

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "INVALID" in response.json()["error"]
    assert "FPE, FPH, FPT" in response.json()["error"]


def test_invalid_contract_type_returns_400(jwt_client):
    response = jwt_client.get(URL, {"contractType": "INVALID"})

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "INVALID" in response.json()["error"]
    assert "CONTRACTUEL, TERRITORIAL, TITULAIRE_CONTRACTUEL" in response.json()["error"]


def test_invalid_experience_level_returns_400(jwt_client):
    response = jwt_client.get(URL, {"experienceLevel": "INVALID"})

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "INVALID" in response.json()["error"]
    assert "CONFIRME, DEBUTANT, EXPERT" in response.json()["error"]


def test_invalid_management_returns_400(jwt_client):
    response = jwt_client.get(URL, {"management": "INVALID"})

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "INVALID" in response.json()["error"]
    assert "AVEC, SANS" in response.json()["error"]


def test_invalid_working_place_returns_400(jwt_client):
    response = jwt_client.get(URL, {"workingPlace": "INVALID"})

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "INVALID" in response.json()["error"]
    assert "NON_DEFINI, SUR_SITE, TELETRAVAIL" in response.json()["error"]


def test_invalid_region_returns_400(jwt_client):
    response = jwt_client.get(URL, {"region": "INVALID"})

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "INVALID" in response.json()["error"]


def test_invalid_department_returns_400(jwt_client):
    response = jwt_client.get(URL, {"department": "INVALID"})

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "INVALID" in response.json()["error"]


def test_invalid_country_returns_400(jwt_client):
    response = jwt_client.get(URL, {"country": "INVALID"})

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "INVALID" in response.json()["error"]


def test_invalid_area_returns_400(jwt_client):
    response = jwt_client.get(URL, {"area": "INVALID"})

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "INVALID" in response.json()["error"]


def test_invalid_domain_returns_400(jwt_client):
    response = jwt_client.get(URL, {"domain": "INVALID"})

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "INVALID" in response.json()["error"]


def test_positive_publication_date_returns_400(jwt_client):
    response = jwt_client.get(URL, {"publicationDate": "7"})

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
