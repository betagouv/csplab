from functools import partial
from typing import Any

from django.db import transaction

from application.notifications.services.deliver_email import deliver_email_task
from infrastructure.django_apps.notifications.models import SentEmailModel


def send_email(
    *, recipient: str, template_name: str, template_params: dict[str, Any]
) -> SentEmailModel:
    sent_email = SentEmailModel.objects.create(
        recipient=recipient,
        template_name=template_name,
        template_params=template_params,
    )
    transaction.on_commit(partial(deliver_email_task, sent_email.id))
    return sent_email
