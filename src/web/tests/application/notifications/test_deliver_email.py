import json
from datetime import timedelta
from unittest.mock import patch
from uuid import uuid4

import pytest
import requests
from django.test import override_settings
from django.utils import timezone

from application.notifications.services.deliver_email import (
    RecipientDomainNotAllowed,
    TransientDeliveryError,
    deliver_email,
    requeue_stale_pending_emails,
)
from infrastructure.django_apps.notifications.models import SentEmailModel
from infrastructure.django_apps.notifications.sent_email_status import (
    SentEmailStatus,
)
from infrastructure.factories.notifications.sent_email_django_factory import (
    EmailBlocklistEntryDjangoFactory,
    SentEmailDjangoFactory,
)
from tests.application.notifications.conftest import accepted, scaleway_response

TEMPLATE_PARAMS = {"organisme_name": "DINUM", "url": "https://csplab.example/x"}


@pytest.fixture(name="sent_email")
def sent_email_fixture(db):
    return SentEmailDjangoFactory(
        recipient="agent@beta.gouv.fr", template_params=TEMPLATE_PARAMS
    )


def test_sends_rendered_email_and_records_scaleway_id(sent_email, scaleway_api):
    scaleway_email_id = uuid4()
    scaleway_api.return_value = scaleway_response(
        200, accepted(sent_email.recipient, scaleway_email_id)
    )

    deliver_email(sent_email.id, is_last_attempt=False)

    sent_email.refresh_from_db()
    assert sent_email.status == SentEmailStatus.QUEUED
    assert sent_email.scaleway_email_id == scaleway_email_id
    assert sent_email.sent_at is not None
    payload = json.loads(scaleway_api.call_args.kwargs["data"])
    assert payload["to"] == [{"email": "agent@beta.gouv.fr"}]
    assert payload["subject"] == "Invitation à rejoindre DINUM"
    assert "https://csplab.example/x" in payload["html"]


def test_does_not_send_twice(sent_email, scaleway_api):
    scaleway_api.return_value = scaleway_response(
        200, accepted(sent_email.recipient, uuid4())
    )

    deliver_email(sent_email.id, is_last_attempt=False)
    deliver_email(sent_email.id, is_last_attempt=False)

    assert scaleway_api.call_count == 1


def test_client_error_fails_without_retry(sent_email, scaleway_api):
    scaleway_api.return_value = scaleway_response(400, {"message": "invalid"})

    deliver_email(sent_email.id, is_last_attempt=False)

    sent_email.refresh_from_db()
    assert sent_email.status == SentEmailStatus.FAILED
    assert sent_email.status_history[-1]["reason"] == "api_error_400"


@pytest.mark.parametrize("status_code", [429, 503])
def test_server_error_is_retried(sent_email, scaleway_api, status_code):
    scaleway_api.return_value = scaleway_response(status_code, {})

    with pytest.raises(TransientDeliveryError):
        deliver_email(sent_email.id, is_last_attempt=False)

    sent_email.refresh_from_db()
    assert sent_email.status == SentEmailStatus.PENDING


def test_network_error_is_retried(sent_email, scaleway_api):
    scaleway_api.side_effect = requests.ConnectionError

    with pytest.raises(TransientDeliveryError):
        deliver_email(sent_email.id, is_last_attempt=False)


def test_last_attempt_fails_instead_of_retrying(sent_email, scaleway_api):
    scaleway_api.return_value = scaleway_response(503, {})

    deliver_email(sent_email.id, is_last_attempt=True)

    sent_email.refresh_from_db()
    assert sent_email.status == SentEmailStatus.FAILED
    assert sent_email.status_history[-1]["reason"] == "api_error_503"


@patch("sentry_sdk.capture_exception")
def test_missing_template_fails_without_retry(capture_exception, db, scaleway_api):
    sent_email = SentEmailDjangoFactory(
        template_name="unknown_template", template_params=TEMPLATE_PARAMS
    )

    deliver_email(sent_email.id, is_last_attempt=False)

    sent_email.refresh_from_db()
    assert sent_email.status == SentEmailStatus.FAILED
    assert sent_email.status_history[-1]["reason"] == "template_error"
    capture_exception.assert_called_once_with()
    scaleway_api.assert_not_called()


@override_settings(EMAIL_RECIPIENT_ALLOWED_DOMAINS=["beta.gouv.fr"])
@patch("sentry_sdk.capture_exception")
def test_recipient_outside_allowed_domains_is_not_sent(
    capture_exception, db, scaleway_api
):
    sent_email = SentEmailDjangoFactory(
        recipient="candidat@example.com", template_params=TEMPLATE_PARAMS
    )

    deliver_email(sent_email.id, is_last_attempt=False)

    sent_email.refresh_from_db()
    assert sent_email.status == SentEmailStatus.FAILED
    assert sent_email.status_history[-1]["reason"] == "recipient_domain_not_allowed"
    scaleway_api.assert_not_called()
    (error,) = capture_exception.call_args.args
    assert isinstance(error, RecipientDomainNotAllowed)
    assert str(error) == "example.com"


def test_blocklisted_recipient_is_not_sent(sent_email, scaleway_api):
    EmailBlocklistEntryDjangoFactory(email=sent_email.recipient)

    deliver_email(sent_email.id, is_last_attempt=False)

    sent_email.refresh_from_db()
    assert sent_email.status == SentEmailStatus.BLOCKLISTED
    assert sent_email.status_history[-1]["reason"] == "local_blocklist"
    scaleway_api.assert_not_called()


def test_expired_blocklist_entry_does_not_block(sent_email, scaleway_api):
    EmailBlocklistEntryDjangoFactory(
        email=sent_email.recipient, ends_at=timezone.now() - timedelta(minutes=1)
    )
    scaleway_api.return_value = scaleway_response(
        200, accepted(sent_email.recipient, uuid4())
    )

    deliver_email(sent_email.id, is_last_attempt=False)

    sent_email.refresh_from_db()
    assert sent_email.status == SentEmailStatus.QUEUED


def test_requeues_only_emails_pending_for_too_long(
    sent_email, scaleway_api, huey_immediate
):
    SentEmailModel.objects.filter(pk=sent_email.pk).update(
        created_at=timezone.now() - timedelta(minutes=20)
    )
    recent = SentEmailDjangoFactory()
    scaleway_api.return_value = scaleway_response(
        200, accepted(sent_email.recipient, uuid4())
    )

    requeue_stale_pending_emails()

    sent_email.refresh_from_db()
    recent.refresh_from_db()
    assert sent_email.status == SentEmailStatus.QUEUED
    assert recent.status == SentEmailStatus.PENDING
