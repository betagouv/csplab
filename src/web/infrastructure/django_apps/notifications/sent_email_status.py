from datetime import datetime

from django.db import models


class SentEmailStatus(models.TextChoices):
    PENDING = "pending", "En attente d'envoi"
    QUEUED = "queued", "Pris en charge par Scaleway"
    DEFERRED = "deferred", "Remise différée"
    DELIVERED = "delivered", "Remis"
    DROPPED = "dropped", "Rejeté"
    MAILBOX_NOT_FOUND = "mailbox_not_found", "Adresse inexistante"
    SPAM = "spam", "Classé en spam"
    BLOCKLISTED = "blocklisted", "Adresse bloquée"
    FAILED = "failed", "Échec"


FINAL_STATUSES = frozenset(
    {
        SentEmailStatus.DELIVERED,
        SentEmailStatus.DROPPED,
        SentEmailStatus.MAILBOX_NOT_FOUND,
        SentEmailStatus.SPAM,
        SentEmailStatus.BLOCKLISTED,
        SentEmailStatus.FAILED,
    }
)

REJECTION_PRIORITY = (
    SentEmailStatus.MAILBOX_NOT_FOUND,
    SentEmailStatus.BLOCKLISTED,
    SentEmailStatus.SPAM,
    SentEmailStatus.DROPPED,
)


def _is_more_specific_rejection(current: SentEmailStatus, new: SentEmailStatus) -> bool:
    return (
        current in REJECTION_PRIORITY
        and new in REJECTION_PRIORITY
        and REJECTION_PRIORITY.index(new) < REJECTION_PRIORITY.index(current)
    )


def should_replace_status(
    current: SentEmailStatus,
    current_at: datetime,
    new: SentEmailStatus,
    new_at: datetime,
) -> bool:
    if new == current:
        return False
    if current in FINAL_STATUSES:
        if current == SentEmailStatus.DELIVERED:
            return new == SentEmailStatus.SPAM
        return _is_more_specific_rejection(current, new)
    if new in FINAL_STATUSES:
        return True
    return new_at >= current_at


TEM_EVENT_STATUSES = {
    "email_queued": SentEmailStatus.QUEUED,
    "email_deferred": SentEmailStatus.DEFERRED,
    "email_delivered": SentEmailStatus.DELIVERED,
    "email_dropped": SentEmailStatus.DROPPED,
    "email_mailbox_not_found": SentEmailStatus.MAILBOX_NOT_FOUND,
    "email_spam": SentEmailStatus.SPAM,
    "email_blocklisted": SentEmailStatus.BLOCKLISTED,
}

TEM_FAILURE_FLAGS = (
    ("mailbox_not_found", SentEmailStatus.MAILBOX_NOT_FOUND),
    ("blocklisted", SentEmailStatus.BLOCKLISTED),
    ("spam", SentEmailStatus.SPAM),
    ("hard_bounce", SentEmailStatus.DROPPED),
)


def status_from_tem_email(status: str, flags: list[str]) -> SentEmailStatus | None:
    if status == "sent":
        return SentEmailStatus.SPAM if "spam" in flags else SentEmailStatus.DELIVERED
    if status == "failed":
        return next(
            (mapped for flag, mapped in TEM_FAILURE_FLAGS if flag in flags),
            SentEmailStatus.DROPPED,
        )
    if status == "canceled":
        return SentEmailStatus.FAILED
    if "soft_bounce" in flags or "greylisted" in flags:
        return SentEmailStatus.DEFERRED
    return None
