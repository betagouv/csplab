import base64
import json
from datetime import UTC, datetime
from http import HTTPStatus
from unittest.mock import patch

import pytest
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from django.test import override_settings
from django.urls import reverse

from infrastructure.django_apps.notifications.sent_email_status import (
    SentEmailStatus,
)
from infrastructure.external_gateways import scaleway_sns
from infrastructure.factories.notifications.sent_email_django_factory import (
    SentEmailDjangoFactory,
)

TOPIC_ARN = "arn:scw:sns:fr-par:project-c9ac436b:csplab-email-demo"
URL = reverse("notifications:tem_webhook")
SUBSCRIBE_URL = (
    "https://sns.mnq.fr-par.scaleway.com/?Action=ConfirmSubscription&Token=token"
)
KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)


@pytest.fixture(autouse=True)
def topic():
    with override_settings(SCALEWAY_TEM_SNS_TOPIC_ARN=TOPIC_ARN):
        yield


@pytest.fixture(autouse=True)
def signing_certificate():
    with patch.object(scaleway_sns, "signing_certificate") as certificate:
        certificate.return_value.public_key.return_value = KEY.public_key()
        yield


def _signed(message: dict) -> dict:
    message = {
        "MessageId": "message-1",
        "TopicArn": TOPIC_ARN,
        "Timestamp": datetime.now(UTC).isoformat(),
        "SignatureVersion": "1",
        "SigningCertURL": f"{scaleway_sns.SIGNING_CERT_URL_PREFIX}certificate.crt",
        **message,
    }
    signature = KEY.sign(
        scaleway_sns.string_to_sign(message),
        padding.PKCS1v15(),
        hashes.SHA1(),  # noqa: S303
    )
    return {**message, "Signature": base64.b64encode(signature).decode()}


def _notification(event: dict, **overrides) -> dict:
    return _signed({"Type": "Notification", "Message": json.dumps(event), **overrides})


def _subscription_confirmation(subscribe_url: str) -> dict:
    return _signed(
        {
            "Type": "SubscriptionConfirmation",
            "Message": "Confirm the subscription",
            "Token": "token",
            "SubscribeURL": subscribe_url,
        }
    )


def _post(client, message):
    return client.post(URL, data=json.dumps(message), content_type="text/plain")


def test_updates_the_sent_email_from_a_delivered_event(client, db):
    sent_email = SentEmailDjangoFactory(queued=True)
    event = {
        "id": "event-1",
        "type": "email_delivered",
        "email_id": str(sent_email.scaleway_email_id),
        "created_at": "2099-01-01T00:00:00Z",
        "email_response_code": 250,
        "email_response_message": "2.0.0 Ok",
    }

    response = _post(client, _notification(event))

    assert response.status_code == HTTPStatus.OK
    sent_email.refresh_from_db()
    assert sent_email.status == SentEmailStatus.DELIVERED
    assert sent_email.status_history[-1]["response_message"] == "2.0.0 Ok"


def test_a_late_intermediate_event_does_not_move_the_status_back(client, db):
    sent_email = SentEmailDjangoFactory(queued=True)

    def event(event_id, event_type, created_at):
        return {
            "id": event_id,
            "type": event_type,
            "email_id": str(sent_email.scaleway_email_id),
            "created_at": created_at,
        }

    _post(
        client,
        _notification(event("event-2", "email_deferred", "2099-01-01T00:05:00Z")),
    )
    response = _post(
        client,
        _notification(
            event("event-1", "email_queued", "2099-01-01T00:00:00Z"),
            MessageId="message-2",
        ),
    )

    assert response.status_code == HTTPStatus.OK
    sent_email.refresh_from_db()
    assert sent_email.status == SentEmailStatus.DEFERRED
    assert [entry["event_id"] for entry in sent_email.status_history][-2:] == [
        "event-2",
        "event-1",
    ]


def test_rejects_a_tampered_message(client, db):
    message = _notification({"type": "email_delivered"})
    message["Message"] = json.dumps({"type": "email_spam"})

    assert _post(client, message).status_code == HTTPStatus.FORBIDDEN


def test_rejects_a_message_with_an_invalid_unicode_character(client, db):
    message = {**_notification({"type": "email_delivered"}), "Message": "\ud800"}

    assert _post(client, message).status_code == HTTPStatus.FORBIDDEN


def test_rejects_another_topic(client, db):
    message = _notification({"type": "email_delivered"}, TopicArn="arn:scw:sns:other")

    assert _post(client, message).status_code == HTTPStatus.FORBIDDEN


def test_confirms_the_subscription(client, db):
    with patch("requests.get") as get:
        response = _post(client, _subscription_confirmation(SUBSCRIBE_URL))

    assert response.status_code == HTTPStatus.OK
    get.assert_called_once_with(SUBSCRIBE_URL, timeout=5)


@pytest.mark.parametrize(
    "subscribe_url",
    [
        "https://attacker.example/?Action=Confirm",
        "https://sns.mnq.fr-par.scaleway.com.attacker.example/?Action=Confirm",
    ],
)
def test_does_not_confirm_a_subscription_outside_scaleway(client, db, subscribe_url):
    message = _subscription_confirmation(subscribe_url)

    with patch("requests.get") as get:
        response = _post(client, message)

    assert response.status_code == HTTPStatus.FORBIDDEN
    get.assert_not_called()


def test_rejects_a_body_that_is_not_json(client, db):
    response = client.post(URL, data="not json", content_type="text/plain")

    assert response.status_code == HTTPStatus.BAD_REQUEST


def test_only_accepts_post(client, db):
    assert client.get(URL).status_code == HTTPStatus.METHOD_NOT_ALLOWED


@override_settings(SCALEWAY_TEM_SNS_TOPIC_ARN="")
def test_is_disabled_without_a_topic(client, db):
    assert _post(client, _notification({})).status_code == HTTPStatus.NOT_FOUND
