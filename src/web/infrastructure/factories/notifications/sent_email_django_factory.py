from uuid import uuid4

import factory
from django.utils import timezone
from factory.django import DjangoModelFactory

from infrastructure.django_apps.notifications.models import SentEmailModel
from infrastructure.django_apps.notifications.sent_email_status import (
    SentEmailStatus,
)


class SentEmailDjangoFactory(DjangoModelFactory):
    class Meta:
        model = SentEmailModel

    recipient = factory.Faker("email", domain="beta.gouv.fr")
    template_name = "test_notification"
    template_params = factory.LazyFunction(dict)
    status = SentEmailStatus.PENDING

    class Params:
        queued = factory.Trait(
            status=SentEmailStatus.QUEUED,
            scaleway_email_id=factory.LazyFunction(uuid4),
            sent_at=factory.LazyFunction(timezone.now),
        )
