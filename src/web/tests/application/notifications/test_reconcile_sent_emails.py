from datetime import timedelta
from types import SimpleNamespace

import pytest
import requests
from django.db import connection
from django.utils import timezone
from scaleway_core.api import ScalewayException

from application.notifications.services.reconcile_sent_emails import (
    reconcile_sent_emails,
)
from infrastructure.django_apps.notifications.models import SentEmailModel
from infrastructure.django_apps.notifications.sent_email_status import (
    SentEmailStatus,
)
from infrastructure.factories.notifications.sent_email_django_factory import (
    SentEmailDjangoFactory,
)


def _queued(updated_ago: timedelta):
    return SentEmailDjangoFactory(
        queued=True, status_updated_at=timezone.now() - updated_ago
    )


@pytest.fixture
def api(tem_api):
    return tem_api


def test_updates_emails_without_final_status_for_an_hour(db, api):
    sent_email = _queued(timedelta(hours=2))
    api.get_email.return_value = SimpleNamespace(
        status="sent", flags=[], updated_at=timezone.now()
    )

    reconcile_sent_emails()

    api.get_email.assert_called_once_with(email_id=str(sent_email.scaleway_email_id))
    sent_email.refresh_from_db()
    assert sent_email.status == SentEmailStatus.DELIVERED
    assert sent_email.status_history[-1]["source"] == "reconciliation"


def test_skips_recent_and_old_emails(db, api):
    _queued(timedelta(minutes=10))
    _queued(timedelta(days=8))

    reconcile_sent_emails()

    api.get_email.assert_not_called()


def test_asks_scaleway_before_locking_the_email(transactional_db, api):
    _queued(timedelta(hours=2))
    in_transaction = []

    def get_email(email_id):
        in_transaction.append(connection.in_atomic_block)
        return SimpleNamespace(status="sent", flags=[], updated_at=timezone.now())

    api.get_email.side_effect = get_email

    reconcile_sent_emails()

    assert in_transaction == [False]


@pytest.mark.parametrize(
    "error",
    [
        ScalewayException(requests.Response()),
        requests.ConnectionError(),
        requests.ReadTimeout(),
    ],
)
def test_keeps_going_when_scaleway_fails(db, api, error):
    first = _queued(timedelta(hours=2))
    second = _queued(timedelta(hours=3))
    api.get_email.side_effect = [
        error,
        SimpleNamespace(status="failed", flags=["hard_bounce"], updated_at=None),
    ]

    reconcile_sent_emails()

    statuses = {
        sent_email.pk: sent_email.status
        for sent_email in SentEmailModel.objects.filter(pk__in=[first.pk, second.pk])
    }
    assert sorted(statuses.values()) == [
        SentEmailStatus.DROPPED,
        SentEmailStatus.QUEUED,
    ]
