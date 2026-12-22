from datetime import datetime
from typing import Any
from uuid import uuid4

from django.db import models
from django.db.models.functions import Lower
from django.utils import timezone

from infrastructure.django_apps.notifications.sent_email_status import (
    SentEmailStatus,
    should_replace_status,
)
from infrastructure.django_apps.utils.models import BaseDatedModel


class BlocklistReason(models.TextChoices):
    MAILBOX_NOT_FOUND = "mailbox_not_found", "Adresse inexistante"
    MAILBOX_FULL = "mailbox_full", "Boîte pleine"
    SPAM = "spam", "Signalement en spam"


class EmailBlocklistEntryQuerySet(models.QuerySet):
    def active(self, now: datetime) -> "EmailBlocklistEntryQuerySet":
        return self.filter(models.Q(ends_at__isnull=True) | models.Q(ends_at__gt=now))

    def for_email(self, email: str) -> "EmailBlocklistEntryQuerySet":
        return self.filter(email=email.lower())

    def from_scaleway(self) -> "EmailBlocklistEntryQuerySet":
        return self.filter(scaleway_blocklist_id__isnull=False)

    def expired_before(self, moment: datetime) -> "EmailBlocklistEntryQuerySet":
        return self.filter(ends_at__lt=moment)

    def spam_reported_before(self, moment: datetime) -> "EmailBlocklistEntryQuerySet":
        return self.filter(reason=BlocklistReason.SPAM, created_at__lt=moment)


class EmailBlocklistEntryModel(BaseDatedModel):
    id = models.UUIDField(primary_key=True, default=uuid4)
    email = models.EmailField()
    reason = models.CharField(max_length=20, choices=BlocklistReason.choices)
    scaleway_blocklist_id = models.UUIDField(null=True, blank=True, unique=True)
    ends_at = models.DateTimeField(null=True, blank=True)

    objects = EmailBlocklistEntryQuerySet.as_manager()

    class Meta:
        db_table = "email_blocklist_entry"
        verbose_name = "Adresse bloquée"
        verbose_name_plural = "Adresses bloquées"
        indexes = [
            models.Index(fields=["email"], name="email_blocklist_email_idx"),
        ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(reason__in=BlocklistReason.values),
                name="email_blocklist_reason_valid",
            ),
            models.CheckConstraint(
                condition=models.Q(email=Lower("email")),
                name="email_blocklist_email_lowercase",
            ),
            models.UniqueConstraint(
                fields=["email"],
                condition=models.Q(reason=BlocklistReason.SPAM),
                name="email_blocklist_unique_spam",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.email} ({self.get_reason_display()})"


class SentEmailQuerySet(models.QuerySet):
    def created_before(self, moment: datetime) -> "SentEmailQuerySet":
        return self.filter(created_at__lt=moment)

    def created_since(self, moment: datetime) -> "SentEmailQuerySet":
        return self.filter(created_at__gte=moment)

    def with_status_since(
        self, statuses: list[SentEmailStatus], moment: datetime
    ) -> "SentEmailQuerySet":
        return self.filter(status__in=statuses, status_updated_at__gte=moment)

    def excluding_reason(self, reason: str) -> "SentEmailQuerySet":
        return self.exclude(status_history__contains=[{"reason": reason}])

    def pending_since_before(self, moment: datetime) -> "SentEmailQuerySet":
        return self.filter(status=SentEmailStatus.PENDING, created_at__lt=moment)

    def awaiting_final_status(
        self, updated_after: datetime, updated_before: datetime
    ) -> "SentEmailQuerySet":
        return self.filter(
            status__in=[SentEmailStatus.QUEUED, SentEmailStatus.DEFERRED],
            scaleway_email_id__isnull=False,
            status_updated_at__gte=updated_after,
            status_updated_at__lt=updated_before,
        )


class SentEmailModel(BaseDatedModel):
    id = models.UUIDField(primary_key=True, default=uuid4)
    recipient = models.EmailField()
    template_name = models.CharField(max_length=100)
    template_params = models.JSONField(default=dict)
    scaleway_email_id = models.UUIDField(null=True, blank=True, unique=True)
    status = models.CharField(
        max_length=20, choices=SentEmailStatus.choices, default=SentEmailStatus.PENDING
    )
    status_updated_at = models.DateTimeField(default=timezone.now)
    status_history = models.JSONField(default=list)
    sent_at = models.DateTimeField(null=True, blank=True)

    objects = SentEmailQuerySet.as_manager()

    class Meta:
        db_table = "sent_email"
        verbose_name = "Courriel envoyé"
        verbose_name_plural = "Courriels envoyés"
        indexes = [
            models.Index(fields=["recipient"], name="sent_email_recipient_idx"),
            models.Index(fields=["created_at"], name="sent_email_created_at_idx"),
            models.Index(
                fields=["status", "status_updated_at"], name="sent_email_status_idx"
            ),
        ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(status__in=SentEmailStatus.values),
                name="sent_email_status_valid",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.template_name} ({self.get_status_display()})"

    def apply_status(
        self,
        status: SentEmailStatus,
        occurred_at: datetime,
        event_id: str | None = None,
        **details: Any,
    ) -> bool:
        if event_id and any(
            entry.get("event_id") == event_id for entry in self.status_history
        ):
            return False
        self.status_history.append(
            {
                "status": status,
                "at": occurred_at.isoformat(),
                "event_id": event_id,
                **details,
            }
        )
        update_fields = ["status_history", "updated_at"]
        if should_replace_status(
            SentEmailStatus(self.status), self.status_updated_at, status, occurred_at
        ):
            self.status = status
            self.status_updated_at = occurred_at
            update_fields += ["status", "status_updated_at"]
        self.save(update_fields=update_fields)
        return True
