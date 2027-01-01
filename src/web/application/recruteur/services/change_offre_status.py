from datetime import datetime
from uuid import UUID

from django.db import transaction

from application.commons.services.log_action import AuditLogDetails, log_action
from domain.recruteur.errors.offre_errors import OffreEndDateRefused
from infrastructure.django_apps.commons.enums import ActorType, AuditAction, ObjectType
from infrastructure.django_apps.referentiel.models.offer import (
    OfferModel,
    OfferStatus,
    UnpublicationReason,
)
from infrastructure.django_apps.users.models import UserModel


# TODO(#3008): authorize the caller once the offre roles of #3114 are available.
@transaction.atomic
def change_offre_status(
    *,
    offre_id: UUID,
    status: OfferStatus,
    utilisateur: UserModel,
    unpublication_reason: UnpublicationReason | None = None,
    end_publication_date: datetime | None = None,
) -> OfferModel:
    offre = OfferModel.objects.select_for_update().get(pk=offre_id)
    old_status = offre.status
    if end_publication_date is not None:
        if status != OfferStatus.PUBLISHED:
            raise OffreEndDateRefused()
        offre.end_publication_date = end_publication_date
    offre.change_status(status, unpublication_reason)
    offre.save(
        update_fields=[
            "status",
            "status_changed_at",
            "unpublication_reason",
            "archived_at",
            "end_publication_date",
            "updated_at",
        ]
    )
    details: AuditLogDetails = {"statut": status, "ancien_statut": old_status}
    if unpublication_reason:
        details["motif_depublication"] = unpublication_reason
    log_action(
        actor_id=utilisateur.username,
        actor_type=ActorType.AGENT,
        object_type=ObjectType.OFFRE,
        object_id=offre.id,
        action=AuditAction.OFFRE_STATUS_CHANGED,
        details=details,
    )
    return offre
