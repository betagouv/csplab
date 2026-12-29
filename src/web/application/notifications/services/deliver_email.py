import logging
from collections.abc import Iterable
from datetime import timedelta
from fnmatch import fnmatchcase
from http import HTTPStatus
from uuid import UUID

import sentry_sdk
from anymail.exceptions import AnymailAPIError, AnymailRecipientsRefused
from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.db import transaction
from django.template import TemplateDoesNotExist, TemplateSyntaxError
from django.template.loader import render_to_string
from django.utils import timezone
from huey.contrib.djhuey import db_task

from config.logger_names import LoggerName
from infrastructure.django_apps.notifications.models import (
    EmailBlocklistEntryModel,
    SentEmailModel,
)
from infrastructure.django_apps.notifications.sent_email_status import (
    SentEmailStatus,
)

logger = logging.getLogger(LoggerName.NOTIFICATIONS.value)


STALE_PENDING_DELAY = timedelta(minutes=15)
RECIPIENT_DOMAIN_NOT_ALLOWED = "recipient_domain_not_allowed"
TRANSIENT_STATUS_CODES = (HTTPStatus.REQUEST_TIMEOUT, HTTPStatus.TOO_MANY_REQUESTS)


def is_recipient_allowed(recipient: str, allowed_domains: Iterable[str]) -> bool:
    domain = recipient.rpartition("@")[2].lower()
    return any(fnmatchcase(domain, pattern.lower()) for pattern in allowed_domains)


class TransientDeliveryError(Exception):
    pass


class RecipientDomainNotAllowed(Exception):
    pass


def _is_transient(error: AnymailAPIError) -> bool:
    status_code = error.status_code
    return (
        status_code is None
        or status_code in TRANSIENT_STATUS_CODES
        or status_code >= HTTPStatus.INTERNAL_SERVER_ERROR
    )


def _build_message(sent_email: SentEmailModel) -> EmailMultiAlternatives:
    template_dir = f"notifications/emails/{sent_email.template_name}"
    context = sent_email.template_params
    message = EmailMultiAlternatives(
        subject=render_to_string(f"{template_dir}/subject.txt", context).strip(),
        body=render_to_string(f"{template_dir}/body.txt", context),
        to=[sent_email.recipient],
    )
    message.attach_alternative(
        render_to_string(f"{template_dir}/body.html", context), "text/html"
    )
    return message


def _fail(sent_email: SentEmailModel, reason: str) -> None:
    sent_email.apply_status(SentEmailStatus.FAILED, timezone.now(), reason=reason)
    logger.warning("Email %s failed: %s", sent_email.id, reason)


def deliver_email(sent_email_id: UUID, *, is_last_attempt: bool) -> None:
    with transaction.atomic():
        sent_email = (
            SentEmailModel.objects.select_for_update(skip_locked=True)
            .filter(pk=sent_email_id, status=SentEmailStatus.PENDING)
            .first()
        )
        if sent_email is None:
            return

        if not is_recipient_allowed(
            sent_email.recipient, settings.EMAIL_RECIPIENT_ALLOWED_DOMAINS
        ):
            _fail(sent_email, RECIPIENT_DOMAIN_NOT_ALLOWED)
            sentry_sdk.capture_exception(
                RecipientDomainNotAllowed(sent_email.recipient.rpartition("@")[2])
            )
            return

        if (
            EmailBlocklistEntryModel.objects.for_email(sent_email.recipient)
            .active(timezone.now())
            .exists()
        ):
            sent_email.apply_status(
                SentEmailStatus.BLOCKLISTED, timezone.now(), reason="local_blocklist"
            )
            return

        try:
            message = _build_message(sent_email)
        except (TemplateDoesNotExist, TemplateSyntaxError):
            _fail(sent_email, "template_error")
            sentry_sdk.capture_exception()
            return
        try:
            message.send()
        except AnymailRecipientsRefused:
            _fail(sent_email, "recipient_refused")
            return
        except AnymailAPIError as error:
            if _is_transient(error) and not is_last_attempt:
                raise TransientDeliveryError(str(sent_email.id)) from error
            _fail(sent_email, f"api_error_{error.status_code}")
            return

        anymail_status = getattr(message, "anymail_status", None)
        scaleway_email_id = anymail_status.message_id if anymail_status else None
        sent_email.scaleway_email_id = scaleway_email_id
        sent_email.sent_at = timezone.now()
        sent_email.save(update_fields=["scaleway_email_id", "sent_at", "updated_at"])
        sent_email.apply_status(SentEmailStatus.QUEUED, sent_email.sent_at)
        logger.info(
            "Email %s handed to Scaleway as %s", sent_email.id, scaleway_email_id
        )


@db_task(retries=5, retry_delay=60, context=True)
def deliver_email_task(sent_email_id, task=None):
    deliver_email(sent_email_id, is_last_attempt=task is None or task.retries == 0)


def requeue_stale_pending_emails() -> None:
    stale_ids = SentEmailModel.objects.pending_since_before(
        timezone.now() - STALE_PENDING_DELAY
    ).values_list("id", flat=True)
    for sent_email_id in stale_ids:
        deliver_email_task(sent_email_id)
