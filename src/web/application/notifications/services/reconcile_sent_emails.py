import logging
from datetime import timedelta

from django.db import transaction
from django.utils import timezone
from scaleway_core.api import ScalewayException

from config.logger_names import LoggerName
from infrastructure.django_apps.notifications.models import SentEmailModel
from infrastructure.django_apps.notifications.sent_email_status import (
    should_replace_status,
    status_from_tem_email,
)
from infrastructure.external_gateways.scaleway_tem import tem_api

logger = logging.getLogger(LoggerName.NOTIFICATIONS.value)

RECONCILIATION_DELAY = timedelta(hours=1)
RECONCILIATION_WINDOW = timedelta(days=7)


def reconcile_sent_emails() -> None:
    now = timezone.now()
    stale_ids = SentEmailModel.objects.awaiting_final_status(
        updated_after=now - RECONCILIATION_WINDOW,
        updated_before=now - RECONCILIATION_DELAY,
    ).values_list("id", flat=True)
    if not stale_ids:
        return
    api = tem_api()
    for sent_email_id in stale_ids:
        with transaction.atomic():
            sent_email = (
                SentEmailModel.objects.select_for_update()
                .filter(pk=sent_email_id)
                .first()
            )
            if sent_email is None:
                continue
            try:
                email = api.get_email(email_id=str(sent_email.scaleway_email_id))
            except ScalewayException:
                logger.exception("Could not reconcile email %s", sent_email.id)
                continue
            status = status_from_tem_email(email.status, email.flags)
            occurred_at = email.updated_at or now
            if status and should_replace_status(
                sent_email.status, sent_email.status_updated_at, status, occurred_at
            ):
                sent_email.apply_status(status, occurred_at, source="reconciliation")
