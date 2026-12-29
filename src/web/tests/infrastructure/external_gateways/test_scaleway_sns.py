import base64
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from unittest.mock import patch

import pytest
import time_machine
from cryptography import x509
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.x509.oid import NameOID

from infrastructure.external_gateways import scaleway_sns
from infrastructure.external_gateways.scaleway_sns import (
    InvalidSnsMessage,
    string_to_sign,
    verify_sns_message,
)

TOPIC_ARN = "arn:scw:sns:fr-par:project-c9ac436b:csplab-email-prod"
CERT_URL = f"{scaleway_sns.SIGNING_CERT_URL_PREFIX}sns_certificate_1.crt"
NOW = datetime(2026, 12, 17, 9, 0, tzinfo=UTC)


@dataclass
class Authority:
    key: rsa.RSAPrivateKey
    certificate: x509.Certificate


def _authority(name: str, issuer: Authority | None, *, ca: bool) -> Authority:
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    subject = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, name)])
    signer = issuer or Authority(key, None)  # type: ignore[arg-type]
    certificate = (
        x509.CertificateBuilder()
        .subject_name(subject)
        .issuer_name(issuer.certificate.subject if issuer else subject)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(datetime.now(UTC) - timedelta(days=1))
        .not_valid_after(datetime.now(UTC) + timedelta(days=30))
        .add_extension(x509.BasicConstraints(ca=ca, path_length=None), critical=True)
        .sign(signer.key, hashes.SHA256())
    )
    return Authority(key, certificate)


@pytest.fixture(scope="module")
def pki():
    root = _authority("Scaleway MnQ Root", None, ca=True)
    intermediate = _authority("Scaleway MnQ", root, ca=True)
    leaf = _authority("sns.mnq.fr-par.scaleway.com", intermediate, ca=False)
    rogue_root = _authority("Rogue Root", None, ca=True)
    rogue_leaf = _authority("sns.mnq.fr-par.scaleway.com", rogue_root, ca=False)
    return {
        "root": root,
        "intermediate": intermediate,
        "leaf": leaf,
        "rogue_leaf": rogue_leaf,
    }


@pytest.fixture
def certificates(pki):
    served = {
        CERT_URL: [pki["leaf"].certificate],
        scaleway_sns.TRUST_CHAIN_URL: [
            pki["root"].certificate,
            pki["intermediate"].certificate,
        ],
    }

    def load(url):
        if url not in served:
            raise InvalidSnsMessage("certificate unavailable")
        return served[url]

    scaleway_sns.clear_certificate_cache()
    with (
        patch.object(scaleway_sns, "_load_certificates", side_effect=load) as loader,
        patch.object(
            scaleway_sns, "root_certificate", return_value=pki["root"].certificate
        ),
    ):
        yield served, loader
    scaleway_sns.clear_certificate_cache()


def _signed(message: dict, key: rsa.RSAPrivateKey) -> dict:
    signature = key.sign(string_to_sign(message), padding.PKCS1v15(), hashes.SHA1())  # noqa: S303
    return {**message, "Signature": base64.b64encode(signature).decode()}


def _notification(**overrides) -> dict:
    return {
        "Type": "Notification",
        "MessageId": "message-1",
        "TopicArn": TOPIC_ARN,
        "Message": '{"type": "email_delivered"}',
        "Timestamp": "2026-12-17T08:59:30Z",
        "SignatureVersion": "1",
        "SigningCertURL": CERT_URL,
        **overrides,
    }


def test_string_to_sign_follows_sns_format():
    message = _notification(Subject="Sujet")

    assert string_to_sign(message) == (
        b'Message\n{"type": "email_delivered"}\nMessageId\nmessage-1\n'
        b"Subject\nSujet\nTimestamp\n2026-12-17T08:59:30Z\n"
        b"TopicArn\n" + TOPIC_ARN.encode() + b"\nType\nNotification\n"
    )


def test_accepts_a_notification_signed_through_the_trust_chain(pki, certificates):
    message = _signed(_notification(), pki["leaf"].key)

    verify_sns_message(message, expected_topic_arn=TOPIC_ARN, now=NOW)


def test_accepts_a_subscription_confirmation(pki, certificates):
    message = _signed(
        _notification(
            Type="SubscriptionConfirmation",
            **{"Token": "subscription-token"},
            SubscribeURL="https://sns.mnq.fr-par.scaleway.com/?Action=ConfirmSubscription",
        ),
        pki["leaf"].key,
    )

    verify_sns_message(message, expected_topic_arn=TOPIC_ARN, now=NOW)


def test_rejects_a_tampered_message(pki, certificates):
    message = _signed(_notification(), pki["leaf"].key)
    message["Message"] = '{"type": "email_spam"}'

    with pytest.raises(InvalidSnsMessage, match="invalid signature"):
        verify_sns_message(message, expected_topic_arn=TOPIC_ARN, now=NOW)


@pytest.mark.parametrize(
    "overrides",
    [
        {"Signature": None},
        {"Signature": ""},
        {"Signature": 42},
        {"Timestamp": 1734426000},
        {"Timestamp": "2026-12-17T08:59:30"},
        {"Message": {"type": "email_delivered"}},
        {"Message": "\ud800"},
        {"SigningCertURL": ["https://example.com"]},
        {"Type": ["Notification"]},
    ],
)
def test_rejects_a_malformed_message(pki, certificates, overrides):
    message = {**_signed(_notification(), pki["leaf"].key), **overrides}
    message = {key: value for key, value in message.items() if value is not None}

    with pytest.raises(InvalidSnsMessage):
        verify_sns_message(message, expected_topic_arn=TOPIC_ARN, now=NOW)


def test_does_not_download_again_a_certificate_that_failed(pki, certificates):
    _, loader = certificates
    url = f"{scaleway_sns.SIGNING_CERT_URL_PREFIX}unknown.crt"
    message = _signed(_notification(SigningCertURL=url), pki["leaf"].key)

    for _ in range(2):
        with pytest.raises(InvalidSnsMessage, match="certificate unavailable"):
            verify_sns_message(message, expected_topic_arn=TOPIC_ARN, now=NOW)

    assert loader.call_count == 1


def test_downloads_again_a_failed_certificate_after_a_delay(pki, certificates):
    served, loader = certificates
    url = f"{scaleway_sns.SIGNING_CERT_URL_PREFIX}sns_certificate_2.crt"
    message = _signed(_notification(SigningCertURL=url), pki["leaf"].key)
    with pytest.raises(InvalidSnsMessage):
        verify_sns_message(message, expected_topic_arn=TOPIC_ARN, now=NOW)
    served[url] = [pki["leaf"].certificate]

    with time_machine.travel(datetime.now(UTC) + timedelta(minutes=6)):
        verify_sns_message(message, expected_topic_arn=TOPIC_ARN, now=NOW)


def _exhaust_failed_downloads(key):
    for index in range(scaleway_sns.MAX_FAILED_DOWNLOADS):
        url = f"{scaleway_sns.SIGNING_CERT_URL_PREFIX}unknown_{index}.crt"
        message = _signed(_notification(SigningCertURL=url), key)
        with pytest.raises(InvalidSnsMessage, match="certificate unavailable"):
            verify_sns_message(message, expected_topic_arn=TOPIC_ARN, now=NOW)


def test_stops_downloading_after_too_many_failures(pki, certificates):
    _, loader = certificates
    _exhaust_failed_downloads(pki["leaf"].key)
    message = _signed(_notification(), pki["leaf"].key)

    with pytest.raises(InvalidSnsMessage, match="too many failed"):
        verify_sns_message(message, expected_topic_arn=TOPIC_ARN, now=NOW)

    assert loader.call_count == scaleway_sns.MAX_FAILED_DOWNLOADS


def test_downloads_again_once_the_failures_are_old_enough(pki, certificates):
    _exhaust_failed_downloads(pki["leaf"].key)
    message = _signed(_notification(), pki["leaf"].key)

    with time_machine.travel(datetime.now(UTC) + timedelta(minutes=6)):
        verify_sns_message(message, expected_topic_arn=TOPIC_ARN, now=NOW)


def test_failed_downloads_do_not_evict_a_validated_certificate(pki, certificates):
    _, loader = certificates
    message = _signed(_notification(), pki["leaf"].key)
    verify_sns_message(message, expected_topic_arn=TOPIC_ARN, now=NOW)
    _exhaust_failed_downloads(pki["leaf"].key)
    loader.reset_mock()

    verify_sns_message(message, expected_topic_arn=TOPIC_ARN, now=NOW)

    loader.assert_not_called()


def test_rejects_a_cached_certificate_once_expired(pki, certificates):
    message = _signed(_notification(), pki["leaf"].key)
    verify_sns_message(message, expected_topic_arn=TOPIC_ARN, now=NOW)

    with (
        time_machine.travel(datetime.now(UTC) + timedelta(days=31)),
        pytest.raises(InvalidSnsMessage, match="expired certificate"),
    ):
        verify_sns_message(message, expected_topic_arn=TOPIC_ARN, now=NOW)


def test_rejects_a_certificate_outside_the_trust_chain(pki, certificates):
    served, _ = certificates
    served[CERT_URL] = [pki["rogue_leaf"].certificate]
    message = _signed(_notification(), pki["rogue_leaf"].key)

    with pytest.raises(InvalidSnsMessage, match="untrusted certificate"):
        verify_sns_message(message, expected_topic_arn=TOPIC_ARN, now=NOW)


@pytest.mark.parametrize(
    "url",
    [
        "https://attacker.example/fr-par/sns/sns_certificate_1.crt",
        "http://messaging.s3.fr-par.scw.cloud/fr-par/sns/sns_certificate_1.crt",
        f"{scaleway_sns.SIGNING_CERT_URL_PREFIX}../other/certificate.crt",
        f"{scaleway_sns.SIGNING_CERT_URL_PREFIX}sns_certificate_1.crt?v=2",
        f"{scaleway_sns.SIGNING_CERT_URL_PREFIX}sns_certificate_1.crt#v2",
        f"{scaleway_sns.SIGNING_CERT_URL_PREFIX}./sns_certificate_1.crt",
        f"{scaleway_sns.SIGNING_CERT_URL_PREFIX}%73ns_certificate_1.crt",
        f"{scaleway_sns.SIGNING_CERT_URL_PREFIX}sns_certificate_1.crt\n",
        scaleway_sns.SIGNING_CERT_URL_PREFIX,
    ],
)
def test_rejects_a_certificate_url_outside_scaleway(pki, certificates, url):
    message = _signed(_notification(SigningCertURL=url), pki["leaf"].key)

    with pytest.raises(InvalidSnsMessage, match="unexpected certificate URL"):
        verify_sns_message(message, expected_topic_arn=TOPIC_ARN, now=NOW)


def test_rejects_another_topic(pki, certificates):
    message = _signed(
        _notification(TopicArn="arn:scw:sns:fr-par:project-other:topic"),
        pki["leaf"].key,
    )

    with pytest.raises(InvalidSnsMessage, match="unexpected topic"):
        verify_sns_message(message, expected_topic_arn=TOPIC_ARN, now=NOW)


def test_rejects_an_old_message(pki, certificates):
    message = _signed(_notification(), pki["leaf"].key)

    with pytest.raises(InvalidSnsMessage, match="stale message"):
        verify_sns_message(
            message, expected_topic_arn=TOPIC_ARN, now=NOW + timedelta(hours=2)
        )


def test_rejects_signature_version_2(pki, certificates):
    message = _signed(_notification(SignatureVersion="2"), pki["leaf"].key)

    with pytest.raises(InvalidSnsMessage, match="unsupported signature version"):
        verify_sns_message(message, expected_topic_arn=TOPIC_ARN, now=NOW)


def test_pinned_root_is_the_scaleway_root_valid_until_2032():
    root = scaleway_sns.root_certificate()

    assert root.subject.rfc4514_string() == "CN=Scaleway MnQ Root"
    assert root.not_valid_after_utc == datetime(2032, 6, 25, 23, 15, 27, tzinfo=UTC)


def test_pinned_root_is_valid_for_at_least_six_months():
    expires_at = scaleway_sns.root_certificate().not_valid_after_utc

    assert expires_at - datetime.now(UTC) > timedelta(days=180), (
        f"{scaleway_sns.ROOT_CERTIFICATE_PATH.name} expires on {expires_at:%Y-%m-%d}: "
        f"pin the new root from {scaleway_sns.TRUST_CHAIN_URL}"
    )
