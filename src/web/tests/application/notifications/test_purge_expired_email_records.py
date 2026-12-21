from datetime import timedelta

from django.utils import timezone

from application.notifications.services.purge_expired_email_records import (
    purge_expired_email_records,
)
from infrastructure.django_apps.notifications.models import (
    BlocklistReason,
    EmailBlocklistEntryModel,
    SentEmailModel,
)
from infrastructure.factories.notifications.sent_email_django_factory import (
    EmailBlocklistEntryDjangoFactory,
    SentEmailDjangoFactory,
)


def _sent_email_created(days_ago):
    sent_email = SentEmailDjangoFactory()
    SentEmailModel.objects.filter(pk=sent_email.pk).update(
        created_at=timezone.now() - timedelta(days=days_ago)
    )
    return sent_email


def test_deletes_sent_emails_older_than_a_year(db):
    _sent_email_created(366)
    recent = _sent_email_created(364)

    purge_expired_email_records()

    assert list(SentEmailModel.objects.values_list("pk", flat=True)) == [recent.pk]


def test_deletes_blocklist_entries_expired_for_more_than_a_year(db):
    now = timezone.now()
    EmailBlocklistEntryDjangoFactory(ends_at=now - timedelta(days=366))
    recently_expired = EmailBlocklistEntryDjangoFactory(
        ends_at=now - timedelta(days=30)
    )
    permanent = EmailBlocklistEntryDjangoFactory(ends_at=None)

    purge_expired_email_records()

    assert set(EmailBlocklistEntryModel.objects.values_list("pk", flat=True)) == {
        recently_expired.pk,
        permanent.pk,
    }


def test_deletes_spam_reports_older_than_three_years(db):
    def spam_report(days_ago):
        entry = EmailBlocklistEntryDjangoFactory(
            reason=BlocklistReason.SPAM, scaleway_blocklist_id=None, ends_at=None
        )
        EmailBlocklistEntryModel.objects.filter(pk=entry.pk).update(
            created_at=timezone.now() - timedelta(days=days_ago)
        )
        return entry

    spam_report(3 * 365 + 1)
    recent = spam_report(3 * 365 - 1)

    purge_expired_email_records()

    assert list(EmailBlocklistEntryModel.objects.values_list("pk", flat=True)) == [
        recent.pk
    ]
