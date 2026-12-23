from datetime import timedelta
from types import SimpleNamespace
from uuid import uuid4

import pytest
from django.db import IntegrityError, transaction
from django.test import override_settings
from django.utils import timezone

from application.notifications.services.sync_email_blocklists import (
    sync_email_blocklists,
)
from infrastructure.django_apps.notifications.models import (
    BlocklistReason,
    EmailBlocklistEntryModel,
)
from infrastructure.factories.notifications.sent_email_django_factory import (
    EmailBlocklistEntryDjangoFactory,
)

DOMAIN_ID = str(uuid4())


@pytest.fixture
def api(tem_api):
    with override_settings(SCALEWAY_TEM_DOMAIN_ID=DOMAIN_ID):
        yield tem_api


def _blocklist(email: str, type_: str, ends_at=None, blocklist_id=None):
    return SimpleNamespace(
        id=str(blocklist_id or uuid4()), email=email, type_=type_, ends_at=ends_at
    )


def test_copies_scaleway_blocklists(db, api):
    ends_at = timezone.now() + timedelta(days=7)
    api.list_blocklists_all.return_value = [
        _blocklist("Agent@Beta.Gouv.fr", "mailbox_full", ends_at=ends_at),
        _blocklist("unknown@beta.gouv.fr", "unknown_type"),
    ]

    sync_email_blocklists()

    api.list_blocklists_all.assert_called_once_with(domain_id=DOMAIN_ID)
    entry = EmailBlocklistEntryModel.objects.get()
    assert entry.email == "agent@beta.gouv.fr"
    assert entry.reason == BlocklistReason.MAILBOX_FULL
    assert entry.ends_at == ends_at


def test_removes_entries_unblocked_on_scaleway_and_keeps_spam(db, api):
    unblocked = EmailBlocklistEntryDjangoFactory()
    spam = EmailBlocklistEntryDjangoFactory(
        reason=BlocklistReason.SPAM, scaleway_blocklist_id=None
    )
    still_blocked = EmailBlocklistEntryDjangoFactory()
    api.list_blocklists_all.return_value = [
        _blocklist(
            still_blocked.email,
            "mailbox_not_found",
            blocklist_id=still_blocked.scaleway_blocklist_id,
        )
    ]

    sync_email_blocklists()

    assert set(EmailBlocklistEntryModel.objects.values_list("pk", flat=True)) == {
        spam.pk,
        still_blocked.pk,
    }
    assert not EmailBlocklistEntryModel.objects.filter(pk=unblocked.pk).exists()


@override_settings(SCALEWAY_TEM_DOMAIN_ID="")
def test_does_nothing_without_a_domain(db, tem_api):
    sync_email_blocklists()

    tem_api.list_blocklists_all.assert_not_called()


def test_active_ignores_expired_entries(db):
    now = timezone.now()
    EmailBlocklistEntryDjangoFactory(
        email="expired@beta.gouv.fr", ends_at=now - timedelta(minutes=1)
    )
    EmailBlocklistEntryDjangoFactory(email="blocked@beta.gouv.fr", ends_at=None)

    active = EmailBlocklistEntryModel.objects.active(now)

    assert list(active.values_list("email", flat=True)) == ["blocked@beta.gouv.fr"]


def test_email_is_stored_lowercase(db):
    with pytest.raises(IntegrityError), transaction.atomic():
        EmailBlocklistEntryDjangoFactory(email="Agent@beta.gouv.fr")
