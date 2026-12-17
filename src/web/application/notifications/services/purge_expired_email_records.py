import logging
from datetime import timedelta

from django.utils import timezone

from config.logger_names import LoggerName
from infrastructure.django_apps.notifications.models import (
    EmailBlocklistEntryModel,
    SentEmailModel,
)

logger = logging.getLogger(LoggerName.NOTIFICATIONS.value)

RETENTION = timedelta(days=365)


def purge_expired_email_records() -> None:
    cutoff = timezone.now() - RETENTION
    sent_emails, _ = SentEmailModel.objects.created_before(cutoff).delete()
    blocklist_entries, _ = EmailBlocklistEntryModel.objects.expired_before(
        cutoff
    ).delete()
    logger.info(
        "Purged %s sent emails and %s blocklist entries",
        sent_emails,
        blocklist_entries,
    )
