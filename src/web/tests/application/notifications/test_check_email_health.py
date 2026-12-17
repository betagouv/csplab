import time
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from uuid import uuid4

import pytest
from django.core.cache import cache
from django.test import override_settings
from django.utils import timezone

from application.commons.services.check_health import check_health
from application.notifications.services.check_email_health import (
    TEM_HEALTH_CACHE_KEY,
    email_problems,
    record_tem_health,
)
from infrastructure.django_apps.notifications.models import SentEmailModel
from infrastructure.django_apps.notifications.sent_email_status import (
    SentEmailStatus,
)
from infrastructure.factories.notifications.sent_email_django_factory import (
    SentEmailDjangoFactory,
)

DOMAIN_ID = str(uuid4())
WEBHOOK_ID = str(uuid4())


@pytest.fixture(autouse=True)
def clear_tem_health():
    cache.delete(TEM_HEALTH_CACHE_KEY)
    yield
    cache.delete(TEM_HEALTH_CACHE_KEY)


def _record(status="valid"):
    return SimpleNamespace(status=status)


@pytest.fixture
def api(tem_api):
    with override_settings(
        SCALEWAY_TEM_DOMAIN_ID=DOMAIN_ID, SCALEWAY_TEM_WEBHOOK_ID=WEBHOOK_ID
    ):
        tem_api.get_domain.return_value = SimpleNamespace(
            status="checked", reputation=SimpleNamespace(status="excellent")
        )
        tem_api.get_domain_last_status.return_value = SimpleNamespace(
            spf_record=_record(),
            dkim_record=_record(),
            dmarc_record=_record(),
            mx_record=_record(),
        )
        tem_api.list_webhook_events.return_value = SimpleNamespace(webhook_events=[])
        yield tem_api


def test_no_problem_when_everything_is_fine(db, api):
    SentEmailDjangoFactory(queued=True)
    record_tem_health()

    assert email_problems() == []


def test_reports_scaleway_problems(db, api):
    api.get_domain.return_value = SimpleNamespace(
        status="locked", reputation=SimpleNamespace(status="bad")
    )
    api.get_domain_last_status.return_value.dkim_record = _record("invalid")
    api.list_webhook_events.return_value = SimpleNamespace(
        webhook_events=[SimpleNamespace(created_at=datetime.now(UTC))]
    )

    record_tem_health()

    assert email_problems() == [
        "domain locked",
        "reputation bad",
        "dkim_record invalid",
        "webhook events failed",
    ]


def test_ignores_webhook_failures_already_reported(db, api):
    cache.set(TEM_HEALTH_CACHE_KEY, {"checked_at": time.time(), "problems": []})
    api.list_webhook_events.return_value = SimpleNamespace(
        webhook_events=[
            SimpleNamespace(created_at=datetime.now(UTC) - timedelta(hours=1))
        ]
    )

    record_tem_health()

    assert email_problems() == []


@override_settings(SCALEWAY_TEM_DOMAIN_ID=DOMAIN_ID)
def test_reports_a_stale_scaleway_check(db):
    cache.set(
        TEM_HEALTH_CACHE_KEY,
        {"checked_at": time.time() - 3600, "problems": []},
        timeout=None,
    )

    assert email_problems() == ["scaleway check stale"]


def test_reports_stuck_pending_emails(db):
    sent_email = SentEmailDjangoFactory()
    SentEmailModel.objects.filter(pk=sent_email.pk).update(
        created_at=timezone.now() - timedelta(minutes=20)
    )

    assert email_problems() == ["pending emails stuck"]


def test_reports_too_many_failures(db):
    SentEmailDjangoFactory.create_batch(6, status=SentEmailStatus.FAILED)

    assert email_problems() == ["too many failures"]


def test_reports_spam_and_rejection_rates(db):
    SentEmailDjangoFactory.create_batch(17, queued=True)
    SentEmailDjangoFactory(queued=True, status=SentEmailStatus.SPAM)
    SentEmailDjangoFactory.create_batch(
        2, queued=True, status=SentEmailStatus.MAILBOX_NOT_FOUND
    )

    assert email_problems() == ["spam rate", "rejection rate"]


def test_health_reports_email_problems(db):
    SentEmailDjangoFactory.create_batch(6, status=SentEmailStatus.FAILED)

    report = check_health()

    assert report.results["emails"] is False
    assert report.details["emails"] == "too many failures"
