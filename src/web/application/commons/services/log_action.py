from typing import TypedDict
from uuid import UUID, uuid4

from django.utils import timezone

from infrastructure.django_apps.commons.enums import (
    ActorType,
    AuditAction,
    AuditChangedField,
    AuditDetailCause,
    AuditDetailType,
    AuditRelatedType,
    ObjectType,
)
from infrastructure.django_apps.commons.models import AuditLogModel
from infrastructure.django_apps.recruteur.enums.motif_refus import MotifRefus
from infrastructure.django_apps.referentiel.models.offer import (
    OfferStatus,
    UnpublicationReason,
)
from infrastructure.django_apps.tag.models import TagCategory


class AuditLogDetails(TypedDict, total=False):
    type: AuditDetailType
    id: UUID
    name: str | None
    color: str
    category: TagCategory
    related_type: AuditRelatedType
    related_id: UUID
    role: str
    old_role: str
    offre_role: str
    old_offre_role: str
    old_id: UUID
    old_name: str
    old_color: str
    changed_fields: list[AuditChangedField]
    cause: AuditDetailCause
    is_private: bool
    rejection_reason: MotifRefus
    old_rejection_reason: str | None
    statut: OfferStatus
    ancien_statut: str
    motif_depublication: UnpublicationReason


def log_action(
    *,
    actor_id: UUID | None,
    actor_type: ActorType,
    object_type: ObjectType,
    object_id: UUID,
    action: AuditAction,
    details: AuditLogDetails | None = None,
) -> AuditLogModel:
    return AuditLogModel.objects.create(
        id=uuid4(),
        occurred_at=timezone.now(),
        actor_id=actor_id,
        actor_type=actor_type,
        object_type=object_type,
        object_id=object_id,
        action=action,
        details=details or {},
    )
