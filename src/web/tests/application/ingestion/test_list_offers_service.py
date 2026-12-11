from referentiel.value_objects.verse import Verse

from application.ingestion.interfaces.list_offers_input import GetFilteredOffersInput
from application.ingestion.services.list_offers import list_offers
from infrastructure.factories.ingestion.talentsoft_organisme_django_factory import (
    TalentsoftOrganismeDjangoFactory,
)
from infrastructure.factories.referentiel.offer_django_factory import (
    OfferDjangoFactory,
)


def test_lists_the_offers_matching_the_filters(db):
    offer = OfferDjangoFactory(verse=Verse.FPT.value)
    OfferDjangoFactory(verse=Verse.FPE.value)

    offers = list_offers(
        GetFilteredOffersInput(active=True, verse=[Verse.FPT]), ["reference"]
    )

    assert list(offers) == [offer]


def test_loads_only_what_the_requested_fields_need(db):
    OfferDjangoFactory()

    (offer,) = list_offers(
        GetFilteredOffersInput(active=True), ["reference", "organisation_siret"]
    )

    assert hasattr(offer, "organisation_siret")
    assert not hasattr(offer, "metier_libelle")
    assert {"mission", "criteria", "contacts"} <= offer.get_deferred_fields()
    assert "reference" not in offer.get_deferred_fields()


def _references(**filters) -> list[str]:
    offers = list_offers(GetFilteredOffersInput(active=True, **filters), ["reference"])
    return [offer.reference for offer in offers]


def test_widening_the_radius_includes_farther_offers(db):
    OfferDjangoFactory(reference="PARIS", latitude=48.8566, longitude=2.3522)
    OfferDjangoFactory(reference="LYON", latitude=45.7640, longitude=4.8357)
    paris = {"latitude": 48.8566, "longitude": 2.3522}

    assert _references(**paris, radius_km=50) == ["PARIS"]
    assert set(_references(**paris, radius_km=500)) == {"PARIS", "LYON"}


def test_organization_includes_every_descendant_but_not_the_parent(db):
    parent = TalentsoftOrganismeDjangoFactory(has_children=True)
    child = TalentsoftOrganismeDjangoFactory(parent_code=parent.code, has_children=True)
    grandchild = TalentsoftOrganismeDjangoFactory(parent_code=child.code)
    OfferDjangoFactory(reference="PARENT", talentsoft_organisme_entity_code=parent)
    OfferDjangoFactory(reference="CHILD", talentsoft_organisme_entity_code=child)
    OfferDjangoFactory(
        reference="GRANDCHILD", talentsoft_organisme_entity_code=grandchild
    )

    assert set(_references(organization=[parent.entity_code])) == {
        "PARENT",
        "CHILD",
        "GRANDCHILD",
    }
    assert set(_references(organization=[child.entity_code])) == {
        "CHILD",
        "GRANDCHILD",
    }
    assert _references(organization=["INCONNU"]) == []


def test_keywords_require_every_term_across_fields(db):
    OfferDjangoFactory(reference="MATCH", title="Développeur", organization="Brest")
    OfferDjangoFactory(reference="TITLE", title="Développeur", organization="Nantes")
    OfferDjangoFactory(reference="ORG", title="Comptable", organization="Brest")

    assert _references(keywords="développeur brest") == ["MATCH"]


def test_keywords_rank_title_matches_first(db):
    OfferDjangoFactory(
        reference="MISSION",
        title="Chargé de mission",
        mission="Encadrement d'une équipe de développeurs",
    )
    OfferDjangoFactory(
        reference="TITLE", title="Développeur informatique", mission="Gestion"
    )

    assert _references(keywords="développeur") == ["TITLE", "MISSION"]
