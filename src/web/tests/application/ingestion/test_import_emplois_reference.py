from datetime import UTC, datetime

import pytest
from django.core.management import call_command

from application.ingestion.services.import_emplois_reference import (
    EmploisReferenceImport,
    EmptyEmploisReferenceError,
    import_emplois_reference,
    save_emplois_reference,
)
from config.app_config import AppConfig
from infrastructure.django_apps.referentiel.models.emploi_reference import (
    EmploiReferenceModel,
)
from infrastructure.external_gateways.dtos.ingres_emplois_reference_dtos import (
    IngresEmploiReference,
)
from infrastructure.factories.referentiel.emploi_reference_django_factory import (
    EmploiReferenceDjangoFactory,
)
from infrastructure.factories.referentiel.metier_django_factory import (
    MetierDjangoFactory,
)

ERAGR001_LABEL = (
    "Chargée / Chargé de la sécurité sanitaire de l'alimentation, de la santé "
    "des végétaux et du bien-être animal"
)


def _item(code: str, label: str, functional_area_code: str) -> dict:
    return {
        "identifiant": code,
        "definition": {
            "libelles": {"libelleCourt": label[:40], "libelleLong": label},
            "validite": {"status": "A", "dateDebut": "2021-09-15T00:00:00Z"},
            "domaineFonctionnel": {
                "codeDomaineFonctionnel": functional_area_code,
                "libelleDomaineFonctionnel": "Agriculture",
            },
        },
    }


def _job(code: str, label: str = "Libellé", area: str = "AGR") -> IngresEmploiReference:
    return IngresEmploiReference.model_validate(_item(code, label, area))


def test_creates_emplois_reference_with_long_label_and_functional_area(db):
    result = save_emplois_reference([_job("ERAGR001", ERAGR001_LABEL, "AGR")])

    emploi_reference = EmploiReferenceModel.objects.get()
    assert emploi_reference.code == "ERAGR001"
    assert emploi_reference.label == ERAGR001_LABEL
    assert emploi_reference.functional_area_code == "AGR"
    assert emploi_reference.job_family_referential == "RMFPv2"
    assert result == EmploisReferenceImport(
        created=1, updated=0, archived=0, unlinked_metiers=0
    )


def test_updates_and_unarchives_existing_emplois_reference(db):
    existing = EmploiReferenceDjangoFactory(
        code="ERAGR001", label="Ancien", archived_at=datetime(2026, 1, 1, tzinfo=UTC)
    )

    result = save_emplois_reference([_job("ERAGR001", ERAGR001_LABEL)])

    existing.refresh_from_db()
    assert existing.label == ERAGR001_LABEL
    assert existing.archived_at is None
    assert result.updated == 1


def test_archives_emplois_reference_no_longer_in_force(db):
    gone = EmploiReferenceDjangoFactory(code="ERAGR002")

    result = save_emplois_reference([_job("ERAGR001")])

    gone.refresh_from_db()
    assert gone.archived_at is not None
    assert result.archived == 1


def test_links_metiers_to_their_emploi_reference(db):
    linked = MetierDjangoFactory(offer_family_code="ERAGR001")
    unlinked = MetierDjangoFactory(offer_family_code="ERAGR999")

    result = save_emplois_reference([_job("ERAGR001")])

    linked.refresh_from_db()
    unlinked.refresh_from_db()
    assert linked.emploi_reference.code == "ERAGR001"
    assert unlinked.emploi_reference is None
    assert result.unlinked_metiers == 1


def test_refuses_an_empty_import_without_archiving(db):
    emploi_reference = EmploiReferenceDjangoFactory()

    with pytest.raises(EmptyEmploisReferenceError):
        save_emplois_reference([])

    emploi_reference.refresh_from_db()
    assert emploi_reference.archived_at is None


@pytest.fixture
def ingres_emplois_reference(httpx_mock):
    config = AppConfig.from_django_settings()
    httpx_mock.add_response(
        method="POST",
        url=f"{config.piste_oauth_base_url}api/oauth/token",
        json={"access_token": "fake_token", "expires_in": 3600},
    )
    httpx_mock.add_response(
        method="GET",
        url=f"{config.ingres_base_url}/RMFP_EMPL_REF_CSP",
        match_params={"enVigueur": "true", "full": "true"},
        json={"itemCount": 1, "items": [_item("ERAGR001", ERAGR001_LABEL, "AGR")]},
    )


def test_import_emplois_reference_from_ingres(db, ingres_emplois_reference):
    result = import_emplois_reference()

    assert result.created == 1
    assert EmploiReferenceModel.objects.get().label == ERAGR001_LABEL


def test_load_emplois_reference_command(db, ingres_emplois_reference):
    call_command("load_emplois_reference")

    assert EmploiReferenceModel.objects.filter(code="ERAGR001").exists()
