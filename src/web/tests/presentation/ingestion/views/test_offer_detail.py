from dataclasses import replace
from datetime import UTC, datetime
from unittest.mock import MagicMock

from django.urls import reverse
from pydantic import HttpUrl
from referentiel.entities.talentsoft_organisme import TalentsoftOrganisme
from referentiel.exceptions.offer_errors import OfferDoesNotExist
from referentiel.value_objects.category import Category
from referentiel.value_objects.diploma import Diploma
from referentiel.value_objects.experience_level import ExperienceLevel
from referentiel.value_objects.language_level import LanguageLevel
from referentiel.value_objects.offer_criteria import OfferCriteria, OfferLanguage
from referentiel.value_objects.offer_nature import OfferNature
from referentiel.value_objects.required_document import RequiredDocument
from rest_framework import status

from application.ingestion.interfaces.get_offer_by_reference_input import (
    GetOfferByReferenceInput,
)
from infrastructure.factories.ingestion.talentsoft_organisme_django_factory import (
    TalentsoftOrganismeDjangoFactory,
)
from infrastructure.factories.referentiel.offer_django_factory import (
    OfferDjangoFactory,
)
from infrastructure.factories.referentiel.offer_factory import OfferFactory
from presentation.ingestion.serializers import (
    FakeTsCodedObjectSerializer,
    FakeTsCustomFieldsSerializer,
    FakeTsOfferDetailSerializer,
    FakeTsOrganisationSerializer,
)
from tests.utils.openapi_test_utils import assert_matches_openapi_schema

URL = reverse("ingestion_fake_ts:offer_detail")


def _make_usecase(mock_container, offer=None, exception=None):
    mock_usecase = MagicMock()
    if exception:
        mock_usecase.execute.side_effect = exception
    else:
        mock_usecase.execute.return_value = offer
    mock_container.get_offer_by_reference_usecase.return_value = mock_usecase
    return mock_usecase


def test_unauthenticated_access(api_client):
    response = api_client.get(URL, {"reference": "REF-1"})
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_valid_api_key_no_longer_grants_access(api_key_client):
    response = api_key_client.get(URL, {"reference": "REF-1"})
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_post_not_allowed(jwt_client):
    response = jwt_client.post(URL)
    assert response.status_code == status.HTTP_405_METHOD_NOT_ALLOWED


def test_missing_reference_returns_400(mock_offer_detail_container, jwt_client):
    _make_usecase(mock_offer_detail_container)

    response = jwt_client.get(URL)

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.json() == {"error": "reference : Ce champ est obligatoire."}


def test_unknown_reference_returns_404(mock_offer_detail_container, jwt_client):
    _make_usecase(mock_offer_detail_container, exception=OfferDoesNotExist("REF-1"))

    response = jwt_client.get(URL, {"reference": "REF-1"})

    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_reference_is_forwarded_to_usecase(mock_offer_detail_container, jwt_client):
    offer = OfferFactory.create_entity(reference="REF-1")
    mock_usecase = _make_usecase(mock_offer_detail_container, offer=offer)

    jwt_client.get(URL, {"reference": "REF-1"})

    mock_usecase.execute.assert_called_once_with(
        GetOfferByReferenceInput(reference="REF-1")
    )


def test_returns_offer_detail(mock_offer_detail_container, jwt_client):
    offer = OfferFactory.create_entity()
    _make_usecase(mock_offer_detail_container, offer=offer)

    response = jwt_client.get(URL, {"reference": offer.reference})

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["reference"] == offer.reference
    assert data["title"] == offer.title
    assert data["organisation"] == {}
    assert data["isAnonymousOrganisation"] is False


def test_response_matches_openapi_schema(mock_offer_detail_container, jwt_client):
    offer = OfferFactory.create_entity()
    _make_usecase(mock_offer_detail_container, offer=offer)

    response = jwt_client.get(URL, {"reference": offer.reference})

    assert_matches_openapi_schema(
        response.json(), "/api/fake-ts/offers/getoffer", method="get"
    )


def test_response_has_no_undeclared_fields(mock_offer_detail_container, jwt_client):
    offer = replace(
        OfferFactory.create_entity(),
        talentsoft_organisme=TalentsoftOrganisme(
            entity_code="ENT-1", code=1, name="Commune de Paris"
        ),
    )
    _make_usecase(mock_offer_detail_container, offer=offer)

    response = jwt_client.get(URL, {"reference": offer.reference})
    data = response.json()

    assert set(data.keys()) == set(FakeTsOfferDetailSerializer().fields.keys())
    assert set(data["organisation"].keys()) == set(
        FakeTsOrganisationSerializer().fields.keys()
    )
    assert set(data["offerFamilyCategory"].keys()) == set(
        FakeTsCodedObjectSerializer().fields.keys()
    )
    assert set(data["customFields"].keys()) == set(
        FakeTsCustomFieldsSerializer().fields.keys()
    )
    custom_fields_serializer = FakeTsCustomFieldsSerializer()
    for name, dynamic_field in data["customFields"].items():
        assert set(dynamic_field.keys()) == set(
            custom_fields_serializer.fields[name].fields.keys()
        )


class TestOfferDetailViewDbVerified:
    def test_response_matches_db_record_field_by_field(self, jwt_client):
        criteria = OfferCriteria(
            diploma_level=Diploma(5),
            diploma="Master",
            experience_level=ExperienceLevel.CONFIRME,
            specialisations=["informatique"],
            documents_requis=[RequiredDocument.CV, RequiredDocument.LETTRE_MOTIVATION],
            languages=[OfferLanguage(iso_code="en", level=LanguageLevel.B2)],
        )
        offer_model = OfferDjangoFactory(
            reference="REF-E2E-1",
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
            end_publication_date=datetime(2024, 9, 30, tzinfo=UTC),
            beginning_date=datetime(2024, 6, 1, tzinfo=UTC),
            application_deadline=datetime(2024, 5, 15, 12, 0, tzinfo=UTC),
            criteria=criteria.to_dict(),
            contract_kind="CDI",
            conditions={
                "duree_contrat": "36 mois",
                "temps_travail": "TEMPS_PLEIN",
                "lieu_de_travail": "SUR_SITE",
                "management": "SANS",
            },
            contacts=[
                {
                    "role": "principal",
                    "texte": "Jeanne Martin",
                    "emails": [],
                }
            ],
            employer="Présentation de l'employeur",
            exercise_conditions="Télétravail possible",
            service_description="Service des ressources humaines",
            complements="Poste à pourvoir immédiatement",
        )

        response = jwt_client.get(URL, {"reference": offer_model.reference})

        assert response.status_code == status.HTTP_200_OK
        assert response.json() == {
            "reference": "REF-E2E-1",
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
            "professionalCategory": None,
            "_links": [],
            "offerUrl": "https://exemple.gouv.fr/offres/e2e-1",
            "_format": None,
            "_metadata": None,
            "urlRedirectionEmployee": None,
            "urlRedirectionApplicant": None,
            "startPublicationDate": "2024-03-01T09:00:00",
            "beginningDate": "2024-06-01T00:00:00",
            "locations": [],
            "applicationUrl": None,
            "endPublicationDate": "2024-09-30T00:00:00",
            "isAnonymousOrganisation": False,
            "organisation": {},
            "operationalManager": None,
            "educationLevel": {
                "code": None,
                "clientCode": "5",
                "label": "5",
                "active": True,
                "parentCode": None,
                "type": "educationLevel",
                "parentType": "",
                "hasChildren": False,
            },
            "diploma": None,
            "experienceLevel": {
                "code": None,
                "clientCode": "CONFIRME",
                "label": "Confirmé",
                "active": True,
                "parentCode": None,
                "type": "experienceLevel",
                "parentType": "",
                "hasChildren": False,
            },
            "languages": [
                {
                    "languageName": {
                        "code": None,
                        "clientCode": "en",
                        "label": "en",
                        "active": True,
                        "parentCode": None,
                        "type": "language",
                        "parentType": "",
                        "hasChildren": False,
                    },
                    "languageLevel": {
                        "code": None,
                        "clientCode": "B2",
                        "label": "B2",
                        "active": True,
                        "parentCode": None,
                        "type": "languageLevel",
                        "parentType": "",
                        "hasChildren": False,
                    },
                }
            ],
            "specialisations": [
                {
                    "code": None,
                    "clientCode": "informatique",
                    "label": "informatique",
                    "active": True,
                    "parentCode": None,
                    "type": "specialisation",
                    "parentType": "",
                    "hasChildren": False,
                }
            ],
            "applicationQuestions": [],
            "attachedFilesUrls": [],
            "geolocation": {"latitude": 48.8566, "longitude": 2.3522},
            "customFields": {
                "offer": {
                    "date1": "2024-05-15T12:00:00",
                    "shortText1": None,
                    "shortText2": None,
                    "shortText3": None,
                    "longText1": None,
                    "longText2": None,
                    "longText3": None,
                    "longText1Formatted": None,
                    "longText2Formatted": None,
                    "longText3Formatted": None,
                    "customCodeTable1": None,
                    "customCodeTable2": {
                        "code": None,
                        "clientCode": "CDI",
                        "label": "CDI",
                        "active": True,
                        "parentCode": None,
                        "type": "Nature du contrat",
                        "parentType": "",
                        "hasChildren": False,
                    },
                    "customCodeTable3": None,
                },
                "description": {
                    "date1": None,
                    "shortText1": None,
                    "shortText2": None,
                    "shortText3": None,
                    "longText1": "Présentation de l'employeur",
                    "longText2": "Télétravail possible",
                    "longText3": "Service des ressources humaines",
                    "longText1Formatted": "<p>Présentation de l'employeur</p>",
                    "longText2Formatted": "<p>Télétravail possible</p>",
                    "longText3Formatted": "<p>Service des ressources humaines</p>",
                    "customCodeTable1": {
                        "code": None,
                        "clientCode": "A",
                        "label": "Catégorie A (cadre)",
                        "active": True,
                        "parentCode": None,
                        "type": "Catégorie",
                        "parentType": "",
                        "hasChildren": False,
                    },
                    "customCodeTable2": None,
                    "customCodeTable3": {
                        "code": None,
                        "clientCode": "TEMPS_PLEIN",
                        "label": "Temps plein",
                        "active": True,
                        "parentCode": None,
                        "type": "Temps de travail",
                        "parentType": "",
                        "hasChildren": False,
                    },
                },
                "applicantCriteria": {
                    "date1": None,
                    "shortText1": None,
                    "shortText2": None,
                    "shortText3": None,
                    "longText1": None,
                    "longText2": None,
                    "longText3": None,
                    "longText1Formatted": None,
                    "longText2Formatted": None,
                    "longText3Formatted": None,
                    "customCodeTable1": {
                        "code": None,
                        "clientCode": "Doc_CV_LM",
                        "label": "L'envoi du CV et d'une lettre de motivation "
                        "est obligatoire",
                        "active": True,
                        "parentCode": None,
                        "type": "Documents à transmettre",
                        "parentType": "",
                        "hasChildren": False,
                    },
                    "customCodeTable2": None,
                    "customCodeTable3": None,
                },
                "location": {
                    "date1": None,
                    "shortText1": "Paris",
                    "shortText2": None,
                    "shortText3": None,
                    "longText1": None,
                    "longText2": None,
                    "longText3": None,
                    "longText1Formatted": None,
                    "longText2Formatted": None,
                    "longText3Formatted": None,
                    "customCodeTable1": None,
                    "customCodeTable2": None,
                    "customCodeTable3": None,
                },
                "offerCustomBlock1": {
                    "date1": None,
                    "shortText1": None,
                    "shortText2": None,
                    "shortText3": None,
                    "longText1": "Poste à pourvoir immédiatement",
                    "longText2": None,
                    "longText3": None,
                    "longText1Formatted": "<p>Poste à pourvoir immédiatement</p>",
                    "longText2Formatted": None,
                    "longText3Formatted": None,
                    "customCodeTable1": {
                        "code": None,
                        "clientCode": "SANS",
                        "label": "Sans management",
                        "active": True,
                        "parentCode": None,
                        "type": "Management",
                        "parentType": "",
                        "hasChildren": False,
                    },
                    "customCodeTable2": {
                        "code": None,
                        "clientCode": "SUR_SITE",
                        "label": "Sur site",
                        "active": True,
                        "parentCode": None,
                        "type": "Lieu de travail",
                        "parentType": "",
                        "hasChildren": False,
                    },
                    "customCodeTable3": {
                        "code": None,
                        "clientCode": "",
                        "label": "Master",
                        "active": True,
                        "parentCode": None,
                        "type": "Diplômes d'Etat",
                        "parentType": "",
                        "hasChildren": False,
                    },
                },
                "origin": {
                    "date1": None,
                    "shortText1": None,
                    "shortText2": "Jeanne Martin",
                    "shortText3": None,
                    "longText1": None,
                    "longText2": None,
                    "longText3": None,
                    "longText1Formatted": None,
                    "longText2Formatted": None,
                    "longText3Formatted": None,
                    "customCodeTable1": None,
                    "customCodeTable2": None,
                    "customCodeTable3": None,
                },
            },
        }

    def test_organisation_is_filled_from_talentsoft_organisme(self, jwt_client):
        talentsoft_organisme = TalentsoftOrganismeDjangoFactory(
            entity_code="ENT-1",
            code=1,
            name="Commune de Paris",
            description="Description de la commune",
            url="https://paris.fr",
            phone_number="0102030405",
            post_code="75001",
            latitude=48.8566,
            longitude=2.3522,
            parent_name="Métropole du Grand Paris",
            logo_url="https://paris.fr/logo.png",
            max_delay_for_consent=30,
            retention_period=24,
            general_conditions="Conditions générales",
            personal_data_consent="Consentement",
        )
        offer_model = OfferDjangoFactory(
            reference="REF-TS-1",
            talentsoft_organisme_entity_code=talentsoft_organisme,
        )

        response = jwt_client.get(URL, {"reference": offer_model.reference})

        assert response.status_code == status.HTTP_200_OK
        assert response.json()["organisationDescription"] == "Description de la commune"
        assert response.json()["organisation"] == {
            "entityCode": "ENT-1",
            "name": "Commune de Paris",
            "description": "Description de la commune",
            "url": "https://paris.fr",
            "phoneNumber": "0102030405",
            "postCode": "75001",
            "geolocation": {"latitude": 48.8566, "longitude": 2.3522},
            "parentName": "Métropole du Grand Paris",
            "logoUrl": "https://paris.fr/logo.png",
            "maxDelayForConsent": 30,
            "retentionPeriod": 24,
            "generalConditions": "Conditions générales",
            "personalDataConsent": "Consentement",
        }


def test_returns_error_500(mock_offer_detail_container, jwt_client):
    _make_usecase(mock_offer_detail_container, exception=Exception("db error"))

    response = jwt_client.get(URL, {"reference": "REF-1"})

    assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
