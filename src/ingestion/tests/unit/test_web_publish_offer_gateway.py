import json
from dataclasses import replace
from datetime import datetime, timezone
from typing import cast
from uuid import UUID

import httpx
import pytest
from pydantic import HttpUrl
from pytest_httpx import HTTPXMock
from referentiel.value_objects.area import GeographicalArea
from referentiel.value_objects.category import Category
from referentiel.value_objects.contract_kind import ContractKind
from referentiel.value_objects.country import Country
from referentiel.value_objects.department import Department
from referentiel.value_objects.experience_level import ExperienceLevel
from referentiel.value_objects.language import Language
from referentiel.value_objects.language_level import LanguageLevel
from referentiel.value_objects.limit_date import LimitDate
from referentiel.value_objects.localisation import Localisation
from referentiel.value_objects.offer_conditions import (
    JobVacancy,
    Management,
    WorkingPlace,
)
from referentiel.value_objects.offer_nature import OfferNature
from referentiel.value_objects.region import Region
from referentiel.value_objects.required_document import RequiredDocument
from referentiel.value_objects.verse import Verse

from domain.entities.offer import Offer
from domain.gateways.publish_offer_input import PublishOfferInput
from domain.value_objects.contact import Contact, ContactRole
from infrastructure.di.container import Container
from infrastructure.exceptions.exceptions import ExternalApiError
from infrastructure.external_gateways.base_web_gateway import WebGatewayCredentials
from infrastructure.external_gateways.web_publish_offer_gateway import (
    WebPublishOfferGateway,
)
from tests.conftest import METIERS_URL
from tests.conftest import PUBLISH_OFFER_URL as PUBLISH_URL
from tests.conftest import WEB_API_KEY as API_KEY
from tests.conftest import WEB_BASE_URL as BASE_URL

SOURCE_ID = UUID("11111111-2222-3333-4444-555555555555")
PUBLICATION_DATE = datetime(2024, 1, 15, tzinfo=timezone.utc)

MINIMAL_OFFER = Offer(
    reference="2024-OFFER-001",
    source_id=SOURCE_ID,
    external_id="FPT-2024-OFFER-001",
    title="Software Engineer",
    profile="Profile text",
    mission="Mission text",
    organization="City Hall",
    verse=Verse.FPT,
    category=None,
    offer_nature=OfferNature.TITULAIRE_CONTRACTUEL,
    offer_url=None,
    application_url=None,
    localisation=None,
    publication_date=PUBLICATION_DATE,
    end_publication_date=None,
    beginning_date=None,
    family_code="INF001",
    talentsoft_organisme_entity_code="12345",
)

FULL_OFFER = Offer(
    reference="2024-OFFER-002",
    source_id=SOURCE_ID,
    external_id="FPH-2024-OFFER-002",
    title="Nurse Manager",
    profile="Profile text",
    mission="Mission text",
    organization="Hospital",
    verse=Verse.FPH,
    category=Category.A,
    offer_nature=OfferNature.CONTRACTUEL,
    offer_url=None,
    application_url=None,
    localisation=Localisation(
        area=GeographicalArea.EUROPE,
        country=Country("FRA"),
        region=Region(code="11"),
        department=Department(code="75"),
    ),
    publication_date=PUBLICATION_DATE,
    end_publication_date=None,
    beginning_date=LimitDate(value=datetime(2024, 6, 1, tzinfo=timezone.utc)),
    family_code="MED001",
    talentsoft_organisme_entity_code="67890",
)


@pytest.fixture
def gateway():
    client = httpx.AsyncClient()
    return WebPublishOfferGateway(
        client=client,
        credentials=WebGatewayCredentials(base_url=BASE_URL, api_key=API_KEY),
        metiers_multi_domaines={"ERJUS008", "ERTRA007"},
    )


@pytest.mark.asyncio
async def test_publish_posts_to_correct_url(gateway, httpx_mock: HTTPXMock):
    httpx_mock.add_response(method="POST", url=PUBLISH_URL, status_code=201)

    await gateway.publish(PublishOfferInput(source_id=SOURCE_ID, offer=MINIMAL_OFFER))

    requests = httpx_mock.get_requests()
    assert len(requests) == 1
    assert requests[0].url == PUBLISH_URL


@pytest.mark.asyncio
async def test_publish_sends_api_key_header(gateway, httpx_mock: HTTPXMock):
    httpx_mock.add_response(method="POST", url=PUBLISH_URL, status_code=201)

    await gateway.publish(PublishOfferInput(source_id=SOURCE_ID, offer=MINIMAL_OFFER))

    request = httpx_mock.get_requests()[0]
    assert request.headers["Authorization"] == f"Api-Key {API_KEY}"


@pytest.mark.asyncio
async def test_publish_serializes_minimal_offer(gateway, httpx_mock: HTTPXMock):
    httpx_mock.add_response(method="POST", url=PUBLISH_URL, status_code=201)

    await gateway.publish(PublishOfferInput(source_id=SOURCE_ID, offer=MINIMAL_OFFER))

    body = json.loads(httpx_mock.get_requests()[0].content)
    assert list(body.keys()) == ["source_id", "offres"]
    assert body["source_id"] == str(SOURCE_ID)
    assert len(body["offres"]) == 1
    offer = body["offres"][0]

    assert offer["identification"]["reference"] == "2024-OFFER-001"
    assert offer["identification"]["versant"] == "FPT"
    assert offer["titre"] == "Software Engineer"
    assert "titre_long" not in offer
    assert offer["organisation"]["nom"] == "City Hall"
    assert offer["organisation"]["siret"] is None
    assert offer["organisation"]["talentsoft_organisme_entity_code"] == "12345"
    assert offer["url_offre"] is None
    assert offer["url_candidature"] is None
    assert offer["email_candidature"] is None
    assert offer["profession"]["referentiel"] == "RMFPv2"
    assert offer["profession"] == {"referentiel": "RMFPv2", "metier": "INF001"}
    assert offer["categories"] == []
    assert offer["nature_offre"] == "TITULAIRE_CONTRACTUEL"
    assert offer["type_contrat"] is None
    assert offer["vacance_poste"] is None
    assert offer["description"]["mission"] == "Mission text"
    assert offer["description"]["profil"] == "Profile text"
    assert offer["description"]["employeur"] is None
    assert offer["description"]["complements"] is None
    assert offer["localisation"] is None
    assert offer["criteres"] is None
    assert offer["conditions"] == {
        "temps_travail": "NON_DEFINI",
        "lieu_de_travail": "NON_DEFINI",
    }
    assert offer["contacts"] is None
    assert offer["publication"]["debut_publication"] == "2024-01-15T00:00:00Z"


@pytest.mark.asyncio
async def test_publish_serializes_contract_kind(gateway, httpx_mock: HTTPXMock):
    httpx_mock.add_response(method="POST", url=PUBLISH_URL, status_code=201)
    offer = Offer(**{**MINIMAL_OFFER.__dict__, "contract_kind": ContractKind.CDD})

    await gateway.publish(PublishOfferInput(source_id=SOURCE_ID, offer=offer))

    body = json.loads(httpx_mock.get_requests()[0].content)
    assert body["offres"][0]["type_contrat"] == "CDD"


@pytest.mark.asyncio
async def test_publish_serializes_working_place(gateway, httpx_mock: HTTPXMock):
    httpx_mock.add_response(method="POST", url=PUBLISH_URL, status_code=201)
    offer = Offer(
        **{**MINIMAL_OFFER.__dict__, "working_place": WorkingPlace.TELETRAVAIL}
    )

    await gateway.publish(PublishOfferInput(source_id=SOURCE_ID, offer=offer))

    body = json.loads(httpx_mock.get_requests()[0].content)
    assert body["offres"][0]["conditions"] == {
        "temps_travail": "NON_DEFINI",
        "lieu_de_travail": "TELETRAVAIL",
    }


@pytest.mark.asyncio
async def test_publish_serializes_management(gateway, httpx_mock: HTTPXMock):
    httpx_mock.add_response(method="POST", url=PUBLISH_URL, status_code=201)
    offer = Offer(**{**MINIMAL_OFFER.__dict__, "management": Management.AVEC})

    await gateway.publish(PublishOfferInput(source_id=SOURCE_ID, offer=offer))

    body = json.loads(httpx_mock.get_requests()[0].content)
    assert body["offres"][0]["conditions"] == {
        "temps_travail": "NON_DEFINI",
        "lieu_de_travail": "NON_DEFINI",
        "management": "AVEC",
    }


@pytest.mark.asyncio
async def test_publish_omits_domaine_for_single_domaine_metier(
    gateway, httpx_mock: HTTPXMock
):
    httpx_mock.add_response(method="POST", url=PUBLISH_URL, status_code=201)
    offer = Offer(**{**MINIMAL_OFFER.__dict__, "family_code": "ERSEC031"})

    await gateway.publish(PublishOfferInput(source_id=SOURCE_ID, offer=offer))

    body = json.loads(httpx_mock.get_requests()[0].content)
    assert body["offres"][0]["profession"] == {
        "referentiel": "RMFPv2",
        "metier": "ERSEC031",
    }


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("family_code", "domaine"), [("ERJUS008", "JUS"), ("ERTRA007", "TRA")]
)
async def test_publish_serializes_domaine_skipping_er_prefix_for_multi_domaines_metier(
    gateway, httpx_mock: HTTPXMock, family_code, domaine
):
    httpx_mock.add_response(method="POST", url=PUBLISH_URL, status_code=201)
    offer = Offer(**{**MINIMAL_OFFER.__dict__, "family_code": family_code})

    await gateway.publish(PublishOfferInput(source_id=SOURCE_ID, offer=offer))

    body = json.loads(httpx_mock.get_requests()[0].content)
    assert body["offres"][0]["profession"] == {
        "referentiel": "RMFPv2",
        "domaine": domaine,
        "metier": family_code,
    }


@pytest.mark.asyncio
async def test_container_publishes_with_metiers_multi_domaines_it_loaded(
    httpx_mock: HTTPXMock,
):
    container = Container()
    container.config.web_base_url.from_value(BASE_URL)
    container.config.web_api_key.from_value(API_KEY)
    httpx_mock.add_response(
        url=f"{METIERS_URL}?taille=1000&page=1",
        json={
            "next": None,
            "results": [
                {"code_emploi_csp": "ERJUS008", "domaine_fonctionnel_code": "JUS"},
                {"code_emploi_csp": "ERJUS008", "domaine_fonctionnel_code": "CTL"},
            ],
        },
    )
    httpx_mock.add_response(method="POST", url=PUBLISH_URL, status_code=201)
    offer = replace(MINIMAL_OFFER, family_code="ERJUS008")

    await container.load_metiers_multi_domaines_usecase().execute()
    await container.publish_offer_gateway().publish(
        PublishOfferInput(source_id=SOURCE_ID, offer=offer)
    )

    body = json.loads(httpx_mock.get_requests(method="POST")[0].content)
    assert body["offres"][0]["profession"]["domaine"] == "JUS"


@pytest.mark.asyncio
async def test_publish_uses_end_publication_date_as_fin_publication(
    gateway, httpx_mock: HTTPXMock
):
    httpx_mock.add_response(method="POST", url=PUBLISH_URL, status_code=201)
    offer = Offer(
        **{
            **MINIMAL_OFFER.__dict__,
            "end_publication_date": datetime(2025, 3, 31, tzinfo=timezone.utc),
        }
    )

    await gateway.publish(PublishOfferInput(source_id=SOURCE_ID, offer=offer))

    body = json.loads(httpx_mock.get_requests()[0].content)
    assert body["offres"][0]["publication"]["fin_publication"] == "2025-03-31T00:00:00Z"


@pytest.mark.asyncio
async def test_publish_uses_beginning_date_as_fin_publication(
    gateway, httpx_mock: HTTPXMock
):
    httpx_mock.add_response(method="POST", url=PUBLISH_URL, status_code=201)

    await gateway.publish(PublishOfferInput(source_id=SOURCE_ID, offer=FULL_OFFER))

    body = json.loads(httpx_mock.get_requests()[0].content)
    offer = body["offres"][0]
    assert offer["publication"]["fin_publication"] == "2024-06-01T00:00:00Z"


@pytest.mark.asyncio
async def test_publish_defaults_fin_publication_to_one_year_when_no_beginning_date(
    gateway, httpx_mock: HTTPXMock
):
    httpx_mock.add_response(method="POST", url=PUBLISH_URL, status_code=201)

    await gateway.publish(PublishOfferInput(source_id=SOURCE_ID, offer=MINIMAL_OFFER))

    body = json.loads(httpx_mock.get_requests()[0].content)
    offer = body["offres"][0]
    assert offer["publication"]["fin_publication"] == "2025-01-14T00:00:00Z"


@pytest.mark.asyncio
async def test_publish_serializes_localisation(gateway, httpx_mock: HTTPXMock):
    httpx_mock.add_response(method="POST", url=PUBLISH_URL, status_code=201)

    await gateway.publish(PublishOfferInput(source_id=SOURCE_ID, offer=FULL_OFFER))

    body = json.loads(httpx_mock.get_requests()[0].content)
    offer = body["offres"][0]
    assert offer["localisation"] == [
        {
            "zone_geographique": "EU",
            "pays": "FRA",
            "region": "11",
            "departement": "75",
            "localisation_label": None,
            "latitude": None,
            "longitude": None,
        }
    ]


@pytest.mark.asyncio
async def test_publish_serializes_category(gateway, httpx_mock: HTTPXMock):
    httpx_mock.add_response(method="POST", url=PUBLISH_URL, status_code=201)

    await gateway.publish(PublishOfferInput(source_id=SOURCE_ID, offer=FULL_OFFER))

    body = json.loads(httpx_mock.get_requests()[0].content)
    offer = body["offres"][0]
    assert offer["categories"] == ["A"]


@pytest.mark.asyncio
async def test_publish_serializes_application_url(gateway, httpx_mock: HTTPXMock):
    httpx_mock.add_response(method="POST", url=PUBLISH_URL, status_code=201)
    offer_with_app_url = Offer(
        **{
            **MINIMAL_OFFER.__dict__,
            "application_url": HttpUrl("https://apply.example.com/job/123"),
        }
    )

    await gateway.publish(
        PublishOfferInput(source_id=SOURCE_ID, offer=offer_with_app_url)
    )

    body = json.loads(httpx_mock.get_requests()[0].content)
    offer = body["offres"][0]
    assert offer["url_candidature"] == "https://apply.example.com/job/123"


@pytest.mark.asyncio
async def test_publish_serializes_application_email(gateway, httpx_mock: HTTPXMock):
    httpx_mock.add_response(method="POST", url=PUBLISH_URL, status_code=201)
    offer_with_app_email = Offer(
        **{**MINIMAL_OFFER.__dict__, "application_email": "rh@exemple.gouv.fr"}
    )

    await gateway.publish(
        PublishOfferInput(source_id=SOURCE_ID, offer=offer_with_app_email)
    )

    body = json.loads(httpx_mock.get_requests()[0].content)
    offer = body["offres"][0]
    assert offer["email_candidature"] == "rh@exemple.gouv.fr"
    assert offer["url_candidature"] is None


@pytest.mark.asyncio
async def test_publish_serializes_description_fields(gateway, httpx_mock: HTTPXMock):
    httpx_mock.add_response(method="POST", url=PUBLISH_URL, status_code=201)
    offer = Offer(
        **{
            **MINIMAL_OFFER.__dict__,
            "employer_description": "Présentation de l'employeur",
            "exercise_conditions": "Conditions d'exercice",
            "service_description": "Descriptif du service",
            "complements": "Compléments",
        }
    )

    await gateway.publish(PublishOfferInput(source_id=SOURCE_ID, offer=offer))

    body = json.loads(httpx_mock.get_requests()[0].content)
    assert body["offres"][0]["description"] == {
        "mission": "Mission text",
        "profil": "Profile text",
        "employeur": "Présentation de l'employeur",
        "conditions_exercice": "Conditions d'exercice",
        "descriptif_service": "Descriptif du service",
        "complements": "Compléments",
    }


@pytest.mark.asyncio
async def test_publish_serializes_contract_conditions(gateway, httpx_mock: HTTPXMock):
    httpx_mock.add_response(method="POST", url=PUBLISH_URL, status_code=201)
    offer = Offer(**{**FULL_OFFER.__dict__, "contract_duration": "12 mois"})

    await gateway.publish(PublishOfferInput(source_id=SOURCE_ID, offer=offer))

    body = json.loads(httpx_mock.get_requests()[0].content)
    assert body["offres"][0]["conditions"] == {
        "temps_travail": "NON_DEFINI",
        "lieu_de_travail": "NON_DEFINI",
        "duree_contrat": "12 mois",
        "debut_contrat": "2024-06-01T00:00:00Z",
    }


@pytest.mark.asyncio
async def test_publish_serializes_job_vacancy(gateway, httpx_mock: HTTPXMock):
    httpx_mock.add_response(method="POST", url=PUBLISH_URL, status_code=201)
    offer = Offer(
        **{
            **MINIMAL_OFFER.__dict__,
            "job_vacancy": JobVacancy.NON,
            "beginning_date": LimitDate(
                value=datetime(2024, 6, 1, tzinfo=timezone.utc)
            ),
        }
    )

    await gateway.publish(PublishOfferInput(source_id=SOURCE_ID, offer=offer))

    body = json.loads(httpx_mock.get_requests()[0].content)
    assert body["offres"][0]["vacance_poste"] == "NON"
    assert (
        body["offres"][0]["publication"]["debut_vacance_poste"]
        == "2024-06-01T00:00:00Z"
    )


@pytest.mark.asyncio
async def test_publish_serializes_debut_vacance_poste_without_job_vacancy(
    gateway, httpx_mock: HTTPXMock
):
    httpx_mock.add_response(method="POST", url=PUBLISH_URL, status_code=201)
    offer = Offer(
        **{
            **MINIMAL_OFFER.__dict__,
            "job_vacancy": None,
            "beginning_date": LimitDate(
                value=datetime(2024, 6, 1, tzinfo=timezone.utc)
            ),
        }
    )

    await gateway.publish(PublishOfferInput(source_id=SOURCE_ID, offer=offer))

    body = json.loads(httpx_mock.get_requests()[0].content)
    assert body["offres"][0]["vacance_poste"] is None
    assert (
        body["offres"][0]["publication"]["debut_vacance_poste"]
        == "2024-06-01T00:00:00Z"
    )


@pytest.mark.asyncio
async def test_publish_serializes_fin_candidature(gateway, httpx_mock: HTTPXMock):
    httpx_mock.add_response(method="POST", url=PUBLISH_URL, status_code=201)
    offer = Offer(
        **{
            **MINIMAL_OFFER.__dict__,
            "application_deadline": datetime(2024, 3, 31, tzinfo=timezone.utc),
        }
    )

    await gateway.publish(PublishOfferInput(source_id=SOURCE_ID, offer=offer))

    body = json.loads(httpx_mock.get_requests()[0].content)
    assert body["offres"][0]["publication"]["fin_candidature"] == "2024-03-31T00:00:00Z"


@pytest.mark.asyncio
async def test_publish_serializes_localisation_label(gateway, httpx_mock: HTTPXMock):
    httpx_mock.add_response(method="POST", url=PUBLISH_URL, status_code=201)
    localisation = replace(cast(Localisation, FULL_OFFER.localisation), label="Paris")
    offer = Offer(**{**FULL_OFFER.__dict__, "localisation": localisation})

    await gateway.publish(PublishOfferInput(source_id=SOURCE_ID, offer=offer))

    body = json.loads(httpx_mock.get_requests()[0].content)
    assert body["offres"][0]["localisation"][0]["localisation_label"] == "Paris"


@pytest.mark.asyncio
async def test_publish_serializes_contacts(gateway, httpx_mock: HTTPXMock):
    httpx_mock.add_response(method="POST", url=PUBLISH_URL, status_code=201)
    contacts = [
        Contact(
            role=ContactRole.PRINCIPAL,
            text="Camille Martin : camille.martin@exemple.gouv.fr",
            emails=["camille.martin@exemple.gouv.fr"],
        ),
        Contact(role=ContactRole.AUTRE, text="Service RH"),
    ]
    offer = Offer(**{**MINIMAL_OFFER.__dict__, "contacts": contacts})

    await gateway.publish(PublishOfferInput(source_id=SOURCE_ID, offer=offer))

    body = json.loads(httpx_mock.get_requests()[0].content)
    assert body["offres"][0]["contacts"] == [
        {
            "role": "principal",
            "texte": "Camille Martin : camille.martin@exemple.gouv.fr",
            "emails": ["camille.martin@exemple.gouv.fr"],
        },
        {"role": "autre", "texte": "Service RH", "emails": None},
    ]


def _blank_values(value, path=""):
    if value == [] or (isinstance(value, str) and not value.strip()):
        yield path
    elif isinstance(value, dict):
        for key, child in value.items():
            yield from _blank_values(child, f"{path}.{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from _blank_values(child, f"{path}[{index}]")


@pytest.mark.asyncio
@pytest.mark.parametrize("blank", ["", " \n "], ids=["empty", "whitespace"])
async def test_publish_sends_null_instead_of_blank_text_or_empty_list(
    gateway, httpx_mock: HTTPXMock, blank
):
    # The web API will reject "" and [] in an optional field: send null or omit it.
    httpx_mock.add_response(method="POST", url=PUBLISH_URL, status_code=201)
    offer = Offer(
        **{
            **FULL_OFFER.__dict__,
            "mission": blank,
            "profile": blank,
            "employer_description": blank,
            "exercise_conditions": blank,
            "service_description": blank,
            "complements": blank,
            "contract_duration": blank,
            "legal_basis": blank,
            "education_level": 5,
            "diploma": blank,
            "required_skills": blank,
            "application_email": blank,
            "talentsoft_organisme_entity_code": blank,
            "localisation": replace(
                cast(Localisation, FULL_OFFER.localisation), label=blank
            ),
            "contacts": [Contact(role=ContactRole.AUTRE, text="Service RH")],
        }
    )

    await gateway.publish(PublishOfferInput(source_id=SOURCE_ID, offer=offer))

    body = json.loads(httpx_mock.get_requests()[0].content)
    assert list(_blank_values(body["offres"][0])) == []
    assert body["offres"][0]["criteres"] == {"diplome_niveau": 5}


@pytest.mark.asyncio
async def test_publish_serializes_criteres_with_education_level(
    gateway, httpx_mock: HTTPXMock
):
    httpx_mock.add_response(method="POST", url=PUBLISH_URL, status_code=201)
    offer = Offer(**{**MINIMAL_OFFER.__dict__, "education_level": 5})

    await gateway.publish(PublishOfferInput(source_id=SOURCE_ID, offer=offer))

    body = json.loads(httpx_mock.get_requests()[0].content)
    assert body["offres"][0]["criteres"] == {"diplome_niveau": 5}


@pytest.mark.asyncio
async def test_publish_serializes_criteres_with_experience(
    gateway, httpx_mock: HTTPXMock
):
    httpx_mock.add_response(method="POST", url=PUBLISH_URL, status_code=201)

    offer = Offer(**{**MINIMAL_OFFER.__dict__, "experience": ExperienceLevel.CONFIRME})

    await gateway.publish(PublishOfferInput(source_id=SOURCE_ID, offer=offer))

    body = json.loads(httpx_mock.get_requests()[0].content)
    assert body["offres"][0]["criteres"] == {"experience": "CONFIRME"}


@pytest.mark.asyncio
async def test_publish_serializes_criteres_with_diploma(gateway, httpx_mock: HTTPXMock):
    httpx_mock.add_response(method="POST", url=PUBLISH_URL, status_code=201)
    offer = Offer(**{**MINIMAL_OFFER.__dict__, "diploma": "LICENCE"})

    await gateway.publish(PublishOfferInput(source_id=SOURCE_ID, offer=offer))

    body = json.loads(httpx_mock.get_requests()[0].content)
    assert body["offres"][0]["criteres"] == {"diplome": "LICENCE"}


@pytest.mark.asyncio
@pytest.mark.parametrize("field", ["diploma", "required_skills"])
async def test_publish_sends_no_criteres_when_only_blank_texts(
    gateway, httpx_mock: HTTPXMock, field
):
    httpx_mock.add_response(method="POST", url=PUBLISH_URL, status_code=201)
    offer = Offer(**{**MINIMAL_OFFER.__dict__, field: " \n "})

    await gateway.publish(PublishOfferInput(source_id=SOURCE_ID, offer=offer))

    body = json.loads(httpx_mock.get_requests()[0].content)
    assert body["offres"][0]["criteres"] is None


@pytest.mark.asyncio
async def test_publish_serializes_criteres_with_specialisations(
    gateway, httpx_mock: HTTPXMock
):
    httpx_mock.add_response(method="POST", url=PUBLISH_URL, status_code=201)
    offer = Offer(**{**MINIMAL_OFFER.__dict__, "specialisations": ["SPEC_A", "SPEC_B"]})

    await gateway.publish(PublishOfferInput(source_id=SOURCE_ID, offer=offer))

    body = json.loads(httpx_mock.get_requests()[0].content)
    assert body["offres"][0]["criteres"] == {"specialisations": ["SPEC_A", "SPEC_B"]}


@pytest.mark.asyncio
async def test_publish_serializes_criteres_with_languages(
    gateway, httpx_mock: HTTPXMock
):
    httpx_mock.add_response(method="POST", url=PUBLISH_URL, status_code=201)

    offer = Offer(
        **{
            **MINIMAL_OFFER.__dict__,
            "languages": [Language(iso_code="EN", language_level=LanguageLevel.B2)],
        }
    )

    await gateway.publish(PublishOfferInput(source_id=SOURCE_ID, offer=offer))

    body = json.loads(httpx_mock.get_requests()[0].content)
    assert body["offres"][0]["criteres"] == {
        "langues": [{"iso_code": "EN", "niveau": "B2"}]
    }


@pytest.mark.asyncio
async def test_publish_serializes_criteres_with_required_skills(
    gateway, httpx_mock: HTTPXMock
):
    httpx_mock.add_response(method="POST", url=PUBLISH_URL, status_code=201)
    offer = Offer(
        **{**MINIMAL_OFFER.__dict__, "required_skills": "Travailler en équipe"}
    )

    await gateway.publish(PublishOfferInput(source_id=SOURCE_ID, offer=offer))

    body = json.loads(httpx_mock.get_requests()[0].content)
    assert body["offres"][0]["criteres"] == {
        "competences_requises": "Travailler en équipe"
    }


@pytest.mark.asyncio
async def test_publish_serializes_criteres_with_required_documents(
    gateway, httpx_mock: HTTPXMock
):
    httpx_mock.add_response(method="POST", url=PUBLISH_URL, status_code=201)
    offer = Offer(
        **{
            **MINIMAL_OFFER.__dict__,
            "required_documents": [
                RequiredDocument.CV,
                RequiredDocument.LETTRE_MOTIVATION,
            ],
        }
    )

    await gateway.publish(PublishOfferInput(source_id=SOURCE_ID, offer=offer))

    body = json.loads(httpx_mock.get_requests()[0].content)
    assert body["offres"][0]["criteres"] == {
        "documents_requis": ["CV", "LETTRE_MOTIVATION"]
    }


@pytest.mark.asyncio
async def test_publish_serializes_legal_basis_and_vacancy_notice_url(
    gateway, httpx_mock: HTTPXMock
):
    httpx_mock.add_response(method="POST", url=PUBLISH_URL, status_code=201)
    offer = Offer(
        **{
            **MINIMAL_OFFER.__dict__,
            "legal_basis": "Art. L332-2 du code général de la fonction publique",
            "vacancy_notice_url": HttpUrl("https://www.legifrance.gouv.fr/jorf/id/1"),
        }
    )

    await gateway.publish(PublishOfferInput(source_id=SOURCE_ID, offer=offer))

    body = json.loads(httpx_mock.get_requests()[0].content)
    assert body["offres"][0]["conditions"] == {
        "temps_travail": "NON_DEFINI",
        "lieu_de_travail": "NON_DEFINI",
        "bases_legales": "Art. L332-2 du code général de la fonction publique",
        "note_ouverture_poste_url": "https://www.legifrance.gouv.fr/jorf/id/1",
    }


@pytest.mark.asyncio
async def test_publish_serializes_criteres_as_none_when_no_education_level(
    gateway, httpx_mock: HTTPXMock
):
    httpx_mock.add_response(method="POST", url=PUBLISH_URL, status_code=201)

    await gateway.publish(PublishOfferInput(source_id=SOURCE_ID, offer=MINIMAL_OFFER))

    body = json.loads(httpx_mock.get_requests()[0].content)
    assert body["offres"][0]["criteres"] is None


@pytest.mark.asyncio
async def test_publish_raises_on_http_error(gateway, httpx_mock: HTTPXMock):
    httpx_mock.add_response(method="POST", url=PUBLISH_URL, status_code=500)

    with pytest.raises(httpx.HTTPStatusError):
        await gateway.publish(
            PublishOfferInput(source_id=SOURCE_ID, offer=MINIMAL_OFFER)
        )


@pytest.mark.asyncio
async def test_publish_raises_when_response_contains_errors(
    gateway, httpx_mock: HTTPXMock
):
    httpx_mock.add_response(
        method="POST",
        url=PUBLISH_URL,
        status_code=201,
        json={
            "creees": 0,
            "mises_a_jour": 0,
            "errors": [{"offre": {"reference": "2024-OFFER-001"}, "error": "invalid"}],
        },
    )

    with pytest.raises(ExternalApiError, match="2024-OFFER-001"):
        await gateway.publish(
            PublishOfferInput(source_id=SOURCE_ID, offer=MINIMAL_OFFER)
        )


@pytest.mark.asyncio
async def test_publish_error_message_contains_web_errors(
    gateway, httpx_mock: HTTPXMock
):
    httpx_mock.add_response(
        method="POST",
        url=PUBLISH_URL,
        status_code=201,
        json={
            "creees": 0,
            "mises_a_jour": 0,
            "errors": [
                {
                    "offre": {"reference": "2024-OFFER-001"},
                    "error": {"metier": ["Code métier inconnu : ERMED008."]},
                }
            ],
        },
    )

    with pytest.raises(ExternalApiError, match="Code métier inconnu : ERMED008"):
        await gateway.publish(
            PublishOfferInput(source_id=SOURCE_ID, offer=MINIMAL_OFFER)
        )
