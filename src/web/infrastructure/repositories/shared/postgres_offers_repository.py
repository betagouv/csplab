from typing import List
from uuid import UUID

from ddd.services.logger_interface import ILogger
from django.db import DatabaseError, transaction
from django.db.models import F, Q, prefetch_related_objects
from django.utils import timezone
from referentiel.entities.offer import Offer
from referentiel.exceptions.offer_errors import (
    MultipleOffersFoundForReference,
    OfferDoesNotExist,
)

from domain.ingestion.repositories.ingestion_offers_repository_interface import (
    IIngestionOffersRepository,
)
from infrastructure.django_apps.referentiel.models.offer import (
    OfferModel,
    OfferStatus,
)
from infrastructure.mappers.offer_mapper import OfferMapper


class PostgresOffersRepository(IIngestionOffersRepository):
    def __init__(self, logger: ILogger, mapper: OfferMapper):
        self.logger = logger
        self.mapper = mapper

    def get_by_id(self, offer_id: UUID) -> Offer:
        try:
            offer_model = OfferModel.objects.with_localisations().get(id=offer_id)
            return self.mapper.to_domain(offer_model)
        except OfferModel.DoesNotExist as e:
            raise OfferDoesNotExist(offer_id) from e

    def get_by_ids(self, offer_ids: List[UUID]) -> List[Offer]:
        offers = OfferModel.objects.with_localisations().filter(id__in=offer_ids)
        return [self.mapper.to_domain(offer) for offer in offers]

    def get_by_reference_and_source_id(self, reference: str, source_id: UUID) -> Offer:
        try:
            offer_model = OfferModel.objects.with_localisations().get(
                reference=reference, source_id=source_id
            )
            return self.mapper.to_domain(offer_model)
        except OfferModel.DoesNotExist as e:
            raise OfferDoesNotExist(reference) from e

    def get_by_reference(self, reference: str) -> Offer:
        try:
            offer_model = (
                OfferModel.objects.select_related("talentsoft_organisme_entity_code")
                .with_localisations()
                .get(reference=reference)
            )
        except OfferModel.DoesNotExist as e:
            raise OfferDoesNotExist(reference) from e
        except OfferModel.MultipleObjectsReturned as e:
            raise MultipleOffersFoundForReference(reference) from e
        return self.mapper.to_domain(offer_model)

    def get_all(self) -> List[Offer]:
        offer_models = OfferModel.objects.with_localisations()
        return [self.mapper.to_domain(model) for model in offer_models]

    @transaction.atomic
    def get_pending_processing(self, limit: int = 1000) -> List[Offer]:
        qs = (
            OfferModel.objects.actives()
            .filter(processing=False)
            .filter(Q(processed_at__isnull=True) | Q(updated_at__gt=F("processed_at")))
            .select_for_update(of=("self",), skip_locked=True)[:limit]
        )

        for obj in qs:
            obj.processing = True
        try:
            OfferModel.objects.bulk_update(qs, ["processing"])
        except Exception as e:
            raise DatabaseError(f"Database error during update: {str(e)}") from e

        models = list(qs)
        prefetch_related_objects(models, "localisations")
        return [self.mapper.to_domain(model) for model in models]

    def mark_as_processed(self, offers_list: List[Offer]) -> int:
        try:
            return OfferModel.objects.filter(
                id__in=[obj.id for obj in offers_list]
            ).update(processed_at=timezone.now(), processing=False)
        except Exception as e:
            raise DatabaseError(f"Database error during update: {str(e)}") from e

    def mark_as_pending(self, offers_list: List[Offer]) -> int:
        try:
            return OfferModel.objects.filter(
                id__in=[obj.id for obj in offers_list]
            ).update(processing=False)
        except Exception as e:
            raise DatabaseError(f"Database error during update: {str(e)}") from e

    def mark_as_archived(self, offers_list: List[Offer]) -> int:
        try:
            now = timezone.now()
            return (
                OfferModel.objects.actives()
                .filter(id__in=[obj.id for obj in offers_list])
                .update(
                    status=OfferStatus.ARCHIVED,
                    status_changed_at=now,
                    unpublication_reason=None,
                    archived_at=now,
                )
            )
        except Exception as e:
            raise DatabaseError(f"Database error during update: {str(e)}") from e
