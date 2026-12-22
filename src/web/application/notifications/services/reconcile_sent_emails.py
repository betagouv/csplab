import logging
from datetime import timedelta

import requests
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
    stale_emails = SentEmailModel.objects.awaiting_final_status(
        updated_after=now - RECONCILIATION_WINDOW,
        updated_before=now - RECONCILIATION_DELAY,
    ).values_list("id", "scaleway_email_id")
    if not stale_emails:
        return
    api = tem_api()
    for sent_email_id, scaleway_email_id in stale_emails:
        try:
            email = api.get_email(email_id=str(scaleway_email_id))
        except (ScalewayException, requests.RequestException):
            logger.exception("Could not reconcile email %s", sent_email_id)
            continue
        status = status_from_tem_email(email.status, email.flags)
        if status is None:
            continue
        occurred_at = email.updated_at or now
        with transaction.atomic():
            sent_email = (
                SentEmailModel.objects.select_for_update()
                .filter(pk=sent_email_id)
                .first()
            )
            if sent_email and should_replace_status(
                sent_email.status, sent_email.status_updated_at, status, occurred_at
            ):
                sent_email.apply_status(status, occurred_at, source="reconciliation")
