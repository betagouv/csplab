import time
from datetime import UTC, datetime, timedelta

from django.conf import settings
from django.core.cache import cache
from django.utils import timezone
from scaleway.tem.v1alpha1 import (
    ListWebhookEventsRequestOrderBy,
    WebhookEventStatus,
)

from application.notifications.services.deliver_email import (
    RECIPIENT_DOMAIN_NOT_ALLOWED,
    STALE_PENDING_DELAY,
)
from infrastructure.django_apps.notifications.models import SentEmailModel
from infrastructure.django_apps.notifications.sent_email_status import (
    SentEmailStatus,
)
from infrastructure.external_gateways.scaleway_tem import tem_api

TEM_HEALTH_CACHE_KEY = "health:tem"
TEM_HEALTH_MAX_AGE_SECONDS = 30 * 60
MAX_FAILED_PER_HOUR = 5
MIN_VOLUME_FOR_RATES = 20
MAX_SPAM_RATE = 0.02
MAX_REJECTION_RATE = 0.05
MONTHLY_QUOTA = 10_000
MONTHLY_QUOTA_ALERT_RATIO = 0.8
DEGRADED_REPUTATIONS = ("average", "bad")
MAX_REPUTATION_SCORE_DROP = 10
REJECTED_STATUSES = [SentEmailStatus.DROPPED, SentEmailStatus.MAILBOX_NOT_FOUND]


def record_tem_health() -> None:
    if not settings.SCALEWAY_TEM_DOMAIN_ID:
        return
    previous = cache.get(TEM_HEALTH_CACHE_KEY) or {}
    checked_at = time.time()
    api = tem_api()
    problems = []

    domain = api.get_domain(domain_id=settings.SCALEWAY_TEM_DOMAIN_ID)
    if domain.status != "checked":
        problems.append(f"domain {domain.status}")
    reputation = domain.reputation
    if reputation and reputation.status in DEGRADED_REPUTATIONS:
        problems.append(f"reputation {reputation.status}")
    if (
        reputation
        and reputation.previous_score is not None
        and reputation.previous_score - reputation.score > MAX_REPUTATION_SCORE_DROP
    ):
        problems.append(
            f"reputation score {reputation.previous_score} -> {reputation.score}"
        )

    records = api.get_domain_last_status(domain_id=settings.SCALEWAY_TEM_DOMAIN_ID)
    for name in ("spf_record", "dkim_record", "dmarc_record", "mx_record"):
        record = getattr(records, name)
        if record is None or record.status != "valid":
            problems.append(f"{name} {record.status if record else 'missing'}")

    if settings.SCALEWAY_TEM_WEBHOOK_ID:
        since = datetime.fromtimestamp(
            previous.get("checked_at", checked_at - TEM_HEALTH_MAX_AGE_SECONDS),
            tz=UTC,
        )
        failed = api.list_webhook_events(
            webhook_id=settings.SCALEWAY_TEM_WEBHOOK_ID,
            statuses=[WebhookEventStatus.FAILED],
            order_by=ListWebhookEventsRequestOrderBy.CREATED_AT_DESC,
        ).webhook_events
        if any(event.created_at and event.created_at > since for event in failed):
            problems.append("webhook events failed")

    cache.set(
        TEM_HEALTH_CACHE_KEY,
        {"checked_at": checked_at, "problems": problems},
        timeout=None,
    )


def _tem_problems() -> list[str]:
    if not settings.SCALEWAY_TEM_DOMAIN_ID:
        return []
    health = cache.get(TEM_HEALTH_CACHE_KEY)
    if (
        health is None
        or time.time() - health["checked_at"] > TEM_HEALTH_MAX_AGE_SECONDS
    ):
        return ["scaleway check stale"]
    return health["problems"]


def _delivery_problems(now: datetime) -> list[str]:
    emails = SentEmailModel.objects
    problems = []
    if emails.pending_since_before(now - STALE_PENDING_DELAY).exists():
        problems.append("pending emails stuck")
    failed = emails.with_status_since(
        [SentEmailStatus.FAILED], now - timedelta(hours=1)
    ).excluding_reason(RECIPIENT_DOMAIN_NOT_ALLOWED)
    if failed.count() > MAX_FAILED_PER_HOUR:
        problems.append("too many failures")

    sent_last_day = emails.created_since(now - timedelta(days=1)).count()
    if sent_last_day >= MIN_VOLUME_FOR_RATES:
        day_ago = now - timedelta(days=1)
        spam = emails.with_status_since([SentEmailStatus.SPAM], day_ago).count()
        rejected = emails.with_status_since(REJECTED_STATUSES, day_ago).count()
        if spam / sent_last_day > MAX_SPAM_RATE:
            problems.append("spam rate")
        if rejected / sent_last_day > MAX_REJECTION_RATE:
            problems.append("rejection rate")

    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    if emails.created_since(month_start).count() > MONTHLY_QUOTA * (
        MONTHLY_QUOTA_ALERT_RATIO
    ):
        problems.append("monthly quota")
    return problems


def email_problems() -> list[str]:
    return _delivery_problems(timezone.now()) + _tem_problems()
