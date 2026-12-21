import logging
from datetime import datetime
from typing import Any

from django.db import transaction

from application.notifications.services.sync_email_blocklists import (
    sync_email_blocklists_task,
)
from config.logger_names import LoggerName
from infrastructure.django_apps.notifications.models import (
    BlocklistReason,
    EmailBlocklistEntryModel,
    SentEmailModel,
)
from infrastructure.django_apps.notifications.sent_email_status import (
    TEM_EVENT_STATUSES,
    SentEmailStatus,
)

logger = logging.getLogger(LoggerName.NOTIFICATIONS.value)


def handle_tem_event(event: dict[str, Any]) -> None:
    if event.get("type") == "blocklist_created":
        sync_email_blocklists_task()
        return
    status = TEM_EVENT_STATUSES.get(event.get("type", ""))
    if status is None or not event.get("email_id"):
        logger.info(
            "Ignored TEM event %s of type %s", event.get("id"), event.get("type")
        )
        return

    with transaction.atomic():
        sent_email = (
            SentEmailModel.objects.select_for_update()
            .filter(scaleway_email_id=event["email_id"])
            .first()
        )
        if sent_email is None:
            logger.info("TEM event %s for an unknown email", event.get("id"))
            return
        sent_email.apply_status(
            status,
            datetime.fromisoformat(event["created_at"]),
            event_id=event["id"],
            response_code=event.get("email_response_code"),
            response_message=event.get("email_response_message"),
        )
        if status == SentEmailStatus.SPAM:
            EmailBlocklistEntryModel.objects.get_or_create(
                email=sent_email.recipient.lower(), reason=BlocklistReason.SPAM
            )
