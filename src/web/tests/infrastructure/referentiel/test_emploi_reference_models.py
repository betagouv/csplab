import pytest
from django.db import IntegrityError

from infrastructure.django_apps.referentiel.models.metier import MetierModel
from infrastructure.factories.referentiel.emploi_reference_django_factory import (
    EmploiReferenceDjangoFactory,
)
from infrastructure.factories.referentiel.metier_django_factory import (
    MetierDjangoFactory,
)


def test_code_is_unique_within_a_referential(db):
    EmploiReferenceDjangoFactory(code="ERAGR001")

    with pytest.raises(
        IntegrityError, match="emplois_reference_referential_code_unique"
    ):
        EmploiReferenceDjangoFactory(code="ERAGR001")


def test_code_cannot_be_empty(db):
    with pytest.raises(IntegrityError, match="emplois_reference_code_not_empty"):
        EmploiReferenceDjangoFactory(code="")


def test_link_emplois_reference_links_metiers_by_code(db):
    emploi_reference = EmploiReferenceDjangoFactory(code="ERAGR001")
    first = MetierDjangoFactory(offer_family_code="ERAGR001")
    second = MetierDjangoFactory(offer_family_code="ERAGR001")
    unknown = MetierDjangoFactory(offer_family_code="ERAGR999")

    linked = MetierModel.objects.link_emplois_reference()

    assert linked == MetierModel.objects.count()
    assert set(emploi_reference.metiers.all()) == {first, second}
    unknown.refresh_from_db()
    assert unknown.emploi_reference is None


def test_link_emplois_reference_unlinks_a_metier_whose_code_changed(db):
    emploi_reference = EmploiReferenceDjangoFactory(code="ERAGR001")
    metier = MetierDjangoFactory(offer_family_code="ERAGR002")
    metier.emploi_reference = emploi_reference
    metier.save()

    MetierModel.objects.link_emplois_reference()

    metier.refresh_from_db()
    assert metier.emploi_reference is None
