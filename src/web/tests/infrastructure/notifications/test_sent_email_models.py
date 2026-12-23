from datetime import timedelta
from uuid import uuid4

import pytest
from django.db import IntegrityError, transaction
from django.utils import timezone

from infrastructure.django_apps.notifications.sent_email_status import (
    SentEmailStatus,
)
from infrastructure.factories.notifications.sent_email_django_factory import (
    SentEmailDjangoFactory,
)


def test_scaleway_email_id_is_unique(db):
    sent_email = SentEmailDjangoFactory(queued=True)

    with pytest.raises(IntegrityError), transaction.atomic():
        SentEmailDjangoFactory(
            queued=True, scaleway_email_id=sent_email.scaleway_email_id
        )


def test_apply_status_updates_status_and_history(db):
    sent_email = SentEmailDjangoFactory(queued=True)
    occurred_at = sent_email.status_updated_at + timedelta(seconds=5)

    applied = sent_email.apply_status(
        SentEmailStatus.DELIVERED, occurred_at, event_id="event-1", response_code=250
    )

    sent_email.refresh_from_db()
    assert applied is True
    assert sent_email.status == SentEmailStatus.DELIVERED
    assert sent_email.status_updated_at == occurred_at
    assert sent_email.status_history == [
        {
            "status": "delivered",
            "at": occurred_at.isoformat(),
            "event_id": "event-1",
            "response_code": 250,
        }
    ]


def test_apply_status_ignores_an_event_already_applied(db):
    sent_email = SentEmailDjangoFactory(queued=True)
    occurred_at = timezone.now()
    sent_email.apply_status(SentEmailStatus.DELIVERED, occurred_at, event_id="event-1")

    applied = sent_email.apply_status(
        SentEmailStatus.DELIVERED, occurred_at, event_id="event-1"
    )

    sent_email.refresh_from_db()
    assert applied is False
    assert len(sent_email.status_history) == 1


def test_apply_status_keeps_history_of_an_older_event(db):
    sent_email = SentEmailDjangoFactory(queued=True)
    delivered_at = sent_email.status_updated_at + timedelta(minutes=2)
    sent_email.apply_status(
        SentEmailStatus.DELIVERED, delivered_at, event_id=str(uuid4())
    )

    sent_email.apply_status(
        SentEmailStatus.DEFERRED,
        delivered_at - timedelta(minutes=1),
        event_id=str(uuid4()),
    )

    sent_email.refresh_from_db()
    assert sent_email.status == SentEmailStatus.DELIVERED
    assert sent_email.status_updated_at == delivered_at
    assert [entry["status"] for entry in sent_email.status_history] == [
        "delivered",
        "deferred",
    ]
