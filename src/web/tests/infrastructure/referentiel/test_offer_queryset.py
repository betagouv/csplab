from datetime import datetime, timezone
from uuid import UUID

from referentiel.value_objects.job_family_referential import JobFamilyReferential

from infrastructure.django_apps.referentiel.models.offer import OfferModel
from infrastructure.factories.ingestion.source_django_factory import (
    SourceDjangoFactory,
)
from infrastructure.factories.referentiel.metier_django_factory import (
    MetierDjangoFactory,
)
from infrastructure.factories.referentiel.offer_django_factory import (
    OfferDjangoFactory,
)

NOW = datetime.now(timezone.utc)


def test_by_source_includes_archived_offers(db):
    source = SourceDjangoFactory()
    active_offer = OfferDjangoFactory(source=source)
    archived_offer = OfferDjangoFactory(source=source, archived_at=NOW)
    OfferDjangoFactory()  # other source

    offers = OfferModel.objects.by_source(source.source_id)

    assert set(offers) == {active_offer, archived_offer}


def test_actives_excludes_archived_offers(db):
    source = SourceDjangoFactory()
    active_offer = OfferDjangoFactory(source=source)
    OfferDjangoFactory(source=source, archived_at=NOW)
    OfferDjangoFactory()  # other source

    offers = OfferModel.objects.by_source(source.source_id).actives()

    assert list(offers) == [active_offer]


def test_by_references(db):
    offer = OfferDjangoFactory(reference="REF-1")
    OfferDjangoFactory(reference="REF-2")

    offers = OfferModel.objects.by_references(["REF-1", "REF-3"])

    assert list(offers) == [offer]


def test_with_metier_libelle_takes_the_first_metier_sharing_the_code(db):
    MetierDjangoFactory(
        id=UUID("00000000-0000-4000-8000-000000000002"),
        offer_family_code="FAM00001",
        libelle_long="Second métier",
    )
    MetierDjangoFactory(
        id=UUID("00000000-0000-4000-8000-000000000001"),
        offer_family_code="FAM00001",
        libelle_long="Premier métier",
    )
    OfferDjangoFactory(
        code_emploi_csp="FAM00001", job_family_referential=JobFamilyReferential.RMFPV2
    )

    (offer,) = OfferModel.objects.with_metier_libelle()

    assert offer.metier_libelle == "Premier métier"


def test_with_metier_libelle_is_none_for_an_unknown_code(db):
    MetierDjangoFactory(offer_family_code="FAM00001")
    OfferDjangoFactory(
        code_emploi_csp="FAM99999", job_family_referential=JobFamilyReferential.RMFPV2
    )

    (offer,) = OfferModel.objects.with_metier_libelle()

    assert offer.metier_libelle is None
