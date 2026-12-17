from datetime import datetime
from typing import Any
from uuid import uuid4

from django.db import models
from django.utils import timezone

from infrastructure.django_apps.notifications.sent_email_status import (
    SentEmailStatus,
    should_replace_status,
)
from infrastructure.django_apps.utils.models import BaseDatedModel


class SentEmailQuerySet(models.QuerySet):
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
