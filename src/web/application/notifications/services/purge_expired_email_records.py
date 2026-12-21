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
SPAM_REPORT_RETENTION = timedelta(days=3 * 365)


def purge_expired_email_records() -> None:
    now = timezone.now()
    cutoff = now - RETENTION
    sent_emails, _ = SentEmailModel.objects.created_before(cutoff).delete()
    blocklist_entries, _ = EmailBlocklistEntryModel.objects.expired_before(
        cutoff
    ).delete()
    spam_reports, _ = EmailBlocklistEntryModel.objects.spam_reported_before(
        now - SPAM_REPORT_RETENTION
    ).delete()
    logger.info(
        "Purged %s sent emails, %s blocklist entries and %s spam reports",
        sent_emails,
        blocklist_entries,
        spam_reports,
    )
