from datetime import datetime, timezone

import pytest
from referentiel.value_objects.job_family_referential import JobFamilyReferential

from infrastructure.django_apps.referentiel.models.offer import (
    OfferModel,
    OfferStatus,
    UnpublicationReason,
)
from infrastructure.factories.candidate.candidature_django_factory import (
    CandidatureDjangoFactory,
    create_recrutement_with_candidature,
)
from infrastructure.factories.identite.organisme_django_factory import (
    OrganismeDjangoFactory,
)
from infrastructure.factories.ingestion.source_django_factory import (
    SourceDjangoFactory,
)
from infrastructure.factories.ingestion.talentsoft_organisme_django_factory import (
    TalentsoftOrganismeDjangoFactory,
)
from infrastructure.factories.recruteur.recrutement_django_factory import (
    EtapeDjangoFactory,
    RecrutementDjangoFactory,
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

NOW = datetime.now(timezone.utc)


def test_by_source_includes_archived_offers(db):
    source = SourceDjangoFactory()
    active_offer = OfferDjangoFactory(source=source)
    archived_offer = OfferDjangoFactory(source=source, archived_at=NOW)
    OfferDjangoFactory()  # other source

    offers = OfferModel.objects.by_source(source.source_id)

    assert set(offers) == {active_offer, archived_offer}


def test_actives_excludes_archived_and_draft_offers(db):
    source = SourceDjangoFactory()
    active_offer = OfferDjangoFactory(source=source)
    paused_offer = OfferDjangoFactory(
        source=source,
        status=OfferStatus.UNPUBLISHED,
        unpublication_reason=UnpublicationReason.PAUSED,
    )
    OfferDjangoFactory(source=source, archived_at=NOW)
    OfferDjangoFactory(source=source, status=OfferStatus.DRAFT)
    OfferDjangoFactory()  # other source

    offers = OfferModel.objects.by_source(source.source_id).actives()

    assert set(offers) == {active_offer, paused_offer}


def test_by_references(db):
    offer = OfferDjangoFactory(reference="REF-1")
    OfferDjangoFactory(reference="REF-2")

    offers = OfferModel.objects.by_references(["REF-1", "REF-3"])

    assert list(offers) == [offer]


@pytest.mark.parametrize(
    ("linked_to", "via_talentsoft", "expected"),
    [
        pytest.param("organisme", False, True, id="direct"),
        pytest.param("organisme", True, True, id="via_talentsoft"),
        pytest.param("other_organisme", False, False, id="other_organisme"),
        pytest.param(None, False, False, id="without_organisme"),
    ],
)
def test_by_organisme(db, linked_to, via_talentsoft, expected):
    organismes = {
        "organisme": OrganismeDjangoFactory(),
        "other_organisme": OrganismeDjangoFactory(),
        None: None,
    }
    organisme = organismes[linked_to]
    offer = (
        OfferDjangoFactory(
            talentsoft_organisme_entity_code=TalentsoftOrganismeDjangoFactory(
                organisme=organisme
            )
        )
        if via_talentsoft
        else OfferDjangoFactory(organisme=organisme)
    )

    offers = OfferModel.objects.by_organisme(organismes["organisme"].pk)

    assert list(offers) == ([offer] if expected else [])


def test_with_metier_libelle_takes_the_emploi_reference_label(db):
    emploi_reference = EmploiReferenceDjangoFactory(code="ERAGR001")
    MetierDjangoFactory(offer_family_code="ERAGR001", libelle_long="Premier métier")
    MetierDjangoFactory(offer_family_code="ERAGR001", libelle_long="Second métier")
    OfferDjangoFactory(
        code_emploi_csp="ERAGR001", job_family_referential=JobFamilyReferential.RMFPV2
    )

    (offer,) = OfferModel.objects.with_metier_libelle()

    assert offer.metier_libelle == emploi_reference.label


def test_with_metier_libelle_is_none_for_an_unknown_code(db):
    EmploiReferenceDjangoFactory(code="ERAGR001")
    OfferDjangoFactory(
        code_emploi_csp="ERAGR999", job_family_referential=JobFamilyReferential.RMFPV2
    )

    (offer,) = OfferModel.objects.with_metier_libelle()

    assert offer.metier_libelle is None


def test_with_metier_libelle_is_none_without_referential(db):
    EmploiReferenceDjangoFactory(code="ERAGR001")
    OfferDjangoFactory(code_emploi_csp="ERAGR001", job_family_referential=None)

    (offer,) = OfferModel.objects.with_metier_libelle()

    assert offer.metier_libelle is None


def test_with_candidatures_total_is_none_without_recrutement(db):
    OfferDjangoFactory()

    (offer,) = OfferModel.objects.with_candidatures_total()

    assert offer.candidatures_total is None


def test_with_candidatures_total_is_zero_without_candidature(db):
    RecrutementDjangoFactory()

    (offer,) = OfferModel.objects.with_candidatures_total()

    assert offer.candidatures_total == 0


def test_with_candidatures_total_counts_every_etape_of_its_recrutement(db):
    recrutement, _ = create_recrutement_with_candidature()
    CandidatureDjangoFactory(etape=EtapeDjangoFactory(recrutement=recrutement))
    other_recrutement, _ = create_recrutement_with_candidature()

    totals = OfferModel.objects.with_candidatures_total().values_list(
        "pk", "candidatures_total"
    )

    assert dict(totals) == {recrutement.pk: 2, other_recrutement.pk: 1}
