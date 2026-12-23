import logging
from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID
from zoneinfo import ZoneInfo

from django.db import transaction
from django.utils import timezone
from referentiel.value_objects.localisation import Localisation

from application.commons.services.log_action import log_action
from application.ingestion.services.offer_references import (
    duplicated_references,
    format_reference,
    unknown_generated_references,
)
from domain.ingestion.exceptions.source_authorization_error import (
    SourceAuthorizationError,
)
from infrastructure.authentication.api_key_authentication import (
    IngestionApiKeyUser,
)
from infrastructure.django_apps.commons.enums import ActorType, AuditAction, ObjectType
from infrastructure.django_apps.referentiel.models.offer import (
    OfferModel,
    OfferStatus,
    UnpublicationReason,
)
from infrastructure.django_apps.referentiel.models.offer_localisation import (
    OfferLocalisationModel,
)
from infrastructure.django_apps.referentiel.models.offer_reference_sequence import (
    OfferReferenceSequenceModel,
)
from infrastructure.django_apps.users.models import UserModel

logger = logging.getLogger(__name__)

AUTO_REFERENCE = "auto"
TIMEZONE = ZoneInfo("Europe/Paris")

STATUS_FIELDS = ["status", "status_changed_at", "unpublication_reason"]
UPDATE_FIELDS = [
    "reference",
    "verse",
    "title",
    "profile",
    "mission",
    "categories",
    "offer_nature",
    "organization",
    "offer_url",
    "code_emploi_csp",
    "job_family_referential",
    "local_job_code",
    "functional_area_code",
    "publication_date",
    "end_publication_date",
    "beginning_date",
    "application_deadline",
    "job_vacancy_date",
    "updated_at",
    "archived_at",
    "long_title",
    "application_url",
    "application_email",
    "contract_kind",
    "job_vacancy",
    "position_count",
    "employer",
    "complements",
    "exercise_conditions",
    "service_description",
    "criteria",
    "conditions",
    "contacts",
    "talentsoft_organisme_entity_code",
    "organisme",
    *STATUS_FIELDS,
]


@dataclass
class PendingOffer:
    offer: OfferModel
    localisations: list[Localisation] = field(default_factory=list)


def upsert_offers(
    source_id: UUID,
    pending_offers: list[PendingOffer],
    user: UserModel | IngestionApiKeyUser,
    sent_references: list[str] | None = None,
) -> dict:
    if (
        not isinstance(user, IngestionApiKeyUser)
        and not user.sources.filter(source_id=source_id).exists()
    ):
        raise SourceAuthorizationError({source_id})
    if not pending_offers:
        return {"created": 0, "updated": 0, "offres": []}

    references = [pending.offer.reference for pending in pending_offers]
    rejected = dict.fromkeys(
        duplicated_references(
            ref for ref in sent_references or references if ref != AUTO_REFERENCE
        ),
        "duplicated",
    )
    rejected |= dict.fromkeys(
        unknown_generated_references(source_id, set(references) - rejected.keys()),
        "unknown_generated",
    )
    rejections = [rejected.get(reference) for reference in references]
    accepted = [
        pending for pending in pending_offers if pending.offer.reference not in rejected
    ]

    _generate_auto_references([pending.offer for pending in accepted])
    logger.info("upsert_offers: upserting %d offers", len(accepted))

    with transaction.atomic():
        existing_offers = {
            offer.reference: offer
            for offer in OfferModel.objects.by_source(source_id)
            .by_references({pending.offer.reference for pending in accepted})
            .select_for_update(of=("self",))
            .only("id", "reference", *STATUS_FIELDS)
        }
        new_offers = []
        republished_offers = []
        updated_offers = []
        for pending in accepted:
            offer = pending.offer
            if existing := existing_offers.get(offer.reference):
                offer.id = existing.id
                if _is_republished(existing, offer):
                    republished_offers.append(existing)
                else:
                    for name in STATUS_FIELDS:
                        setattr(offer, name, getattr(existing, name))
                offer.updated_at = timezone.now()
                updated_offers.append(offer)
            else:
                new_offers.append(offer)

        created = len(OfferModel.objects.bulk_create(new_offers))
        updated = (
            OfferModel.objects.bulk_update(updated_offers, fields=UPDATE_FIELDS)
            if updated_offers
            else 0
        )

        for existing in republished_offers:
            log_action(
                actor_id=user.username if isinstance(user, UserModel) else None,
                actor_type=ActorType.AGENT
                if isinstance(user, UserModel)
                else ActorType.SYSTEM,
                object_type=ObjectType.OFFRE,
                object_id=existing.id,
                action=AuditAction.OFFRE_STATUS_CHANGED,
                details={
                    "status": OfferStatus.PUBLISHED,
                    "old_status": existing.status,
                },
            )

        OfferLocalisationModel.objects.filter(
            offer_id__in=[pending.offer.id for pending in accepted]
        ).delete()
        OfferLocalisationModel.objects.bulk_create(
            OfferLocalisationModel.from_localisation(
                pending.offer.id, position, localisation
            )
            for pending in accepted
            for position, localisation in enumerate(pending.localisations)
        )

    logger.info("upsert_offers: created=%d updated=%d", created, updated)
    return {
        "created": created,
        "updated": updated,
        "offres": [
            {
                "reference": pending.offer.reference,
                "statut": rejection
                or (
                    "updated"
                    if pending.offer.reference in existing_offers
                    else "created"
                ),
            }
            for pending, rejection in zip(pending_offers, rejections, strict=True)
        ],
    }


def _is_republished(existing: OfferModel, sent: OfferModel) -> bool:
    return existing.status == OfferStatus.ARCHIVED or (
        existing.unpublication_reason == UnpublicationReason.ENDED
        and not sent.publication_ended
    )


def _generate_auto_references(offers: list[OfferModel]) -> None:
    auto_offers = [offer for offer in offers if offer.reference == AUTO_REFERENCE]
    if not auto_offers:
        return
    year = datetime.now(TIMEZONE).year
    numbers = OfferReferenceSequenceModel.objects.reserve(
        year=year, count=len(auto_offers)
    )
    for offer, number in zip(auto_offers, numbers, strict=True):
        offer.reference = format_reference(year, number)
