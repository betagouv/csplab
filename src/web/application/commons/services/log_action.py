from typing import Any
from uuid import UUID, uuid4

from django.utils import timezone

from infrastructure.django_apps.commons.enums import ActorType, AuditAction, ObjectType
from infrastructure.django_apps.commons.models import AuditLogModel


def log_action(
    *,
    actor_id: UUID,
    actor_type: ActorType,
    object_type: ObjectType,
    object_id: UUID,
    action: AuditAction,
    details: dict[str, Any] | None = None,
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
