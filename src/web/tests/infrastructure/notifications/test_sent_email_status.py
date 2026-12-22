from datetime import UTC, datetime, timedelta

import pytest

from infrastructure.django_apps.notifications.sent_email_status import (
    SentEmailStatus,
    should_replace_status,
    status_from_tem_email,
)

EARLIER = datetime(2026, 12, 17, 9, 0, tzinfo=UTC)
LATER = EARLIER + timedelta(minutes=1)


@pytest.mark.parametrize(
    ("current", "current_at", "new", "new_at", "expected"),
    [
        (SentEmailStatus.PENDING, EARLIER, SentEmailStatus.QUEUED, LATER, True),
        (SentEmailStatus.QUEUED, EARLIER, SentEmailStatus.DEFERRED, LATER, True),
        (SentEmailStatus.DEFERRED, LATER, SentEmailStatus.QUEUED, EARLIER, False),
        (SentEmailStatus.QUEUED, LATER, SentEmailStatus.DELIVERED, EARLIER, True),
        (SentEmailStatus.DELIVERED, EARLIER, SentEmailStatus.DEFERRED, LATER, False),
        (SentEmailStatus.DELIVERED, EARLIER, SentEmailStatus.SPAM, LATER, True),
        (SentEmailStatus.DROPPED, EARLIER, SentEmailStatus.DELIVERED, LATER, False),
        (SentEmailStatus.SPAM, EARLIER, SentEmailStatus.DELIVERED, LATER, False),
        (SentEmailStatus.QUEUED, EARLIER, SentEmailStatus.QUEUED, LATER, False),
        (
            SentEmailStatus.DROPPED,
            LATER,
            SentEmailStatus.MAILBOX_NOT_FOUND,
            EARLIER,
            True,
        ),
        (
            SentEmailStatus.MAILBOX_NOT_FOUND,
            EARLIER,
            SentEmailStatus.DROPPED,
            LATER,
            False,
        ),
        (SentEmailStatus.SPAM, EARLIER, SentEmailStatus.BLOCKLISTED, LATER, True),
        (SentEmailStatus.FAILED, EARLIER, SentEmailStatus.DROPPED, LATER, False),
    ],
)
def test_should_replace_status(current, current_at, new, new_at, expected):
    assert should_replace_status(current, current_at, new, new_at) is expected


@pytest.mark.parametrize(
    ("status", "flags", "expected"),
    [
        ("sent", [], SentEmailStatus.DELIVERED),
        ("sent", ["spam"], SentEmailStatus.SPAM),
        (
            "failed",
            ["hard_bounce", "mailbox_not_found"],
            SentEmailStatus.MAILBOX_NOT_FOUND,
        ),
        ("failed", ["blocklisted"], SentEmailStatus.BLOCKLISTED),
        ("failed", ["hard_bounce"], SentEmailStatus.DROPPED),
        ("canceled", ["send_before_expiration"], SentEmailStatus.FAILED),
        ("sending", ["soft_bounce"], SentEmailStatus.DEFERRED),
        ("new", [], None),
    ],
)
def test_status_from_tem_email(status, flags, expected):
    assert status_from_tem_email(status, flags) == expected
