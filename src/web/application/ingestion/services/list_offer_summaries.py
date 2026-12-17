from application.ingestion.interfaces.list_offers_input import GetFilteredOffersInput
from infrastructure.django_apps.referentiel.models.offer import (
    OfferModel,
    OfferQuerySet,
)


def list_offer_summaries(filters: GetFilteredOffersInput) -> OfferQuerySet:
    return (
        OfferModel.objects.filtered(**vars(filters))
        .select_related("talentsoft_organisme_entity_code")
        .with_localisations()
    )
