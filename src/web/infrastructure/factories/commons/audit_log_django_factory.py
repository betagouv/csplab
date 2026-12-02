from datetime import datetime, timezone
from uuid import uuid4

import factory
from factory.django import DjangoModelFactory

from infrastructure.django_apps.commons.enums import ActorType, AuditAction, ObjectType
from infrastructure.django_apps.commons.models import AuditLogModel


class AuditLogDjangoFactory(DjangoModelFactory):
    class Meta:
        model = AuditLogModel

    id = factory.LazyFunction(uuid4)
    event_id = factory.LazyFunction(uuid4)
    occurred_at = factory.LazyFunction(lambda: datetime.now(tz=timezone.utc))
    actor_id = factory.LazyFunction(uuid4)
    actor_type = ActorType.AGENT
    action = AuditAction.AGENT_PROFILE_CREATED
    object_type = ObjectType.USER
    object_id = factory.LazyFunction(uuid4)
    details = factory.LazyFunction(dict)
