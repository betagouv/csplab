import pytest

from infrastructure.django_apps.recruteur.models.organisme import OrganismeModel
from infrastructure.factories.identite.organisme_django_factory import (
    OrganismeDjangoFactory,
)
from infrastructure.factories.identite.organisme_factory import OrganismeFactory
from infrastructure.mappers.organisme_identite_mapper import OrganismeIdentiteMapper
from infrastructure.repositories.identite.postgres_organisme_repository import (
    PostgresOrganismeRepository,
)


@pytest.fixture(name="repo")
def repo_fixture(db):
    return PostgresOrganismeRepository()


def test_get_ids_by_referentiel_and_external_id_batch(repo):
    model_a = OrganismeDjangoFactory(referentiel="FINESS", external_id="ext-a")
    model_b = OrganismeDjangoFactory(referentiel="RNE", external_id="ext-b")

    ids = repo.get_ids_by_referentiel_and_external_id(
        [("FINESS", "ext-a"), ("RNE", "ext-b"), ("RNE", "unknown")]
    )

    assert ids == {
        ("FINESS", "ext-a"): model_a.id,
        ("RNE", "ext-b"): model_b.id,
    }


def test_get_ids_by_referentiel_and_external_id_batch_vide(repo):
    assert repo.get_ids_by_referentiel_and_external_id([]) == {}


def test_upsert_batch_cree_et_met_a_jour(repo):
    existing = OrganismeDjangoFactory(
        nom="Ancien nom", referentiel="FINESS", external_id="ext-existing"
    )

    organisme_modifie = OrganismeIdentiteMapper().to_domain(existing)
    organisme_modifie.remplacer(
        nom="Nouveau nom",
        versant=organisme_modifie.versant,
        localisation=organisme_modifie.localisation,
        siret=organisme_modifie.siret,
        parent_id=organisme_modifie.parent_id,
        external_id=organisme_modifie.external_id,
        referentiel=organisme_modifie.referentiel,
    )
    organisme_nouveau = OrganismeFactory.create_entity(
        nom="Organisme neuf", referentiel="FINESS", external_id="ext-neuf"
    )

    result = repo.upsert_batch([organisme_modifie, organisme_nouveau])

    assert result == {"created": 1, "updated": 1, "errors": []}
    assert OrganismeModel.objects.get(pk=existing.id).nom == "Nouveau nom"
    assert OrganismeModel.objects.get(pk=organisme_nouveau.entity_id).nom == (
        "Organisme neuf"
    )
