import base64
import binascii
import re
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from functools import cache
from pathlib import Path
from typing import Any

import requests
from cryptography import x509
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa

SIGNING_CERT_URL_PREFIX = "https://messaging.s3.fr-par.scw.cloud/fr-par/sns/"
SUBSCRIBE_URL_PREFIX = "https://sns.mnq.fr-par.scaleway.com/"
SIGNING_CERT_URL_PATTERN = re.compile(
    re.escape(SIGNING_CERT_URL_PREFIX) + r"[A-Za-z0-9_-][A-Za-z0-9._-]*"
)
SUBSCRIBE_URL_PATTERN = re.compile(re.escape(SUBSCRIBE_URL_PREFIX) + r".*")
TRUST_CHAIN_URL = f"{SIGNING_CERT_URL_PREFIX}sns-trust-chain.pem"
ROOT_CERTIFICATE_PATH = Path(__file__).with_name("scaleway_sns_root.pem")
MAX_MESSAGE_AGE = timedelta(hours=1)
MAX_CHAIN_LENGTH = 4
DOWNLOAD_TIMEOUT_SECONDS = 5
FAILED_DOWNLOAD_RETRY_DELAY = timedelta(minutes=5)
MAX_FAILED_DOWNLOADS = 10

SIGNED_KEYS = {
    "Notification": (
        "Message",
        "MessageId",
        "Subject",
        "Timestamp",
        "TopicArn",
        "Type",
    ),
    "SubscriptionConfirmation": (
        "Message",
        "MessageId",
        "SubscribeURL",
        "Timestamp",
        "Token",
        "TopicArn",
        "Type",
    ),
}


class InvalidSnsMessage(Exception):
    pass


def string_to_sign(message: dict[str, Any]) -> bytes:
    lines = []
    for key in SIGNED_KEYS[message["Type"]]:
        if key in message:
            lines += [key, message[key]]
    return ("\n".join(lines) + "\n").encode()


def verify_sns_message(
    message: dict[str, Any], *, expected_topic_arn: str, now: datetime
) -> None:
    if not isinstance(message.get("Type"), str) or message["Type"] not in SIGNED_KEYS:
        raise InvalidSnsMessage("unsupported type")
    if message.get("SignatureVersion") != "1":
        raise InvalidSnsMessage("unsupported signature version")
    if message.get("TopicArn") != expected_topic_arn:
        raise InvalidSnsMessage("unexpected topic")
    string_keys = (*SIGNED_KEYS[message["Type"]], "Signature", "SigningCertURL")
    if any(not isinstance(message.get(key, ""), str) for key in string_keys):
        raise InvalidSnsMessage("malformed message")
    try:
        sent_at = datetime.fromisoformat(message["Timestamp"])
        signature = base64.b64decode(message["Signature"], validate=True)
        signed_content = string_to_sign(message)
    except (KeyError, ValueError, binascii.Error) as error:
        raise InvalidSnsMessage("malformed message") from error
    if sent_at.tzinfo is None:
        raise InvalidSnsMessage("malformed message")
    if not now - MAX_MESSAGE_AGE <= sent_at <= now + MAX_MESSAGE_AGE:
        raise InvalidSnsMessage("stale message")

    public_key = signing_certificate(message.get("SigningCertURL", "")).public_key()
    if not isinstance(public_key, rsa.RSAPublicKey):
        raise InvalidSnsMessage("unexpected key type")
    try:
        # Topics and Events only signs with SignatureVersion 1 (SHA1).
        public_key.verify(
            signature,
            signed_content,
            padding.PKCS1v15(),
            hashes.SHA1(),  # noqa: S303
        )
    except InvalidSignature as error:
        raise InvalidSnsMessage("invalid signature") from error


@dataclass(frozen=True)
class _FailedDownload:
    error: str
    failed_at: datetime


_certificate_chains: dict[str, list[x509.Certificate]] = {}
_failed_downloads: dict[str, _FailedDownload] = {}


def signing_certificate(url: str) -> x509.Certificate:
    if not SIGNING_CERT_URL_PATTERN.fullmatch(url):
        raise InvalidSnsMessage("unexpected certificate URL")
    now = datetime.now(UTC)
    chain = _certificate_chains.get(url)
    if chain is None:
        chain = _fetch_chain(url, now)
        _certificate_chains[url] = chain
    _check_validity(chain, now)
    return chain[0]


def clear_certificate_cache() -> None:
    _certificate_chains.clear()
    _failed_downloads.clear()
    trust_chain.cache_clear()


def _fetch_chain(url: str, now: datetime) -> list[x509.Certificate]:
    for failed_url, failure in list(_failed_downloads.items()):
        if now - failure.failed_at > FAILED_DOWNLOAD_RETRY_DELAY:
            _failed_downloads.pop(failed_url, None)
    if known_failure := _failed_downloads.get(url):
        raise InvalidSnsMessage(known_failure.error)
    # The URL is read before the signature is verified: without this limit, each
    # forged message with a new URL would trigger a download.
    if len(_failed_downloads) >= MAX_FAILED_DOWNLOADS:
        raise InvalidSnsMessage("too many failed certificate downloads")
    try:
        leaf, *intermediates = _load_certificates(url)
        return _check_chain(leaf, intermediates + trust_chain(), root_certificate())
    except InvalidSnsMessage as error:
        _failed_downloads[url] = _FailedDownload(str(error), now)
        raise


@cache
def trust_chain() -> list[x509.Certificate]:
    return _load_certificates(TRUST_CHAIN_URL)


@cache
def root_certificate() -> x509.Certificate:
    return x509.load_pem_x509_certificate(ROOT_CERTIFICATE_PATH.read_bytes())


def _load_certificates(url: str) -> list[x509.Certificate]:
    try:
        response = requests.get(url, timeout=DOWNLOAD_TIMEOUT_SECONDS)
        response.raise_for_status()
        return x509.load_pem_x509_certificates(response.content)
    except (requests.RequestException, ValueError) as error:
        raise InvalidSnsMessage("certificate unavailable") from error


def _is_issued_by(certificate: x509.Certificate, issuer: x509.Certificate) -> bool:
    try:
        certificate.verify_directly_issued_by(issuer)
    except (ValueError, TypeError, InvalidSignature):
        return False
    return True


def _is_ca(certificate: x509.Certificate) -> bool:
    try:
        constraints = certificate.extensions.get_extension_for_class(
            x509.BasicConstraints
        )
    except x509.ExtensionNotFound:
        return False
    return constraints.value.ca


def _check_validity(certificates: list[x509.Certificate], now: datetime) -> None:
    for certificate in certificates:
        if not (
            certificate.not_valid_before_utc <= now <= certificate.not_valid_after_utc
        ):
            raise InvalidSnsMessage("expired certificate")


def _check_chain(
    leaf: x509.Certificate,
    intermediates: list[x509.Certificate],
    root: x509.Certificate,
) -> list[x509.Certificate]:
    path = [leaf]
    certificate = leaf
    for _ in range(MAX_CHAIN_LENGTH):
        if _is_issued_by(certificate, root):
            _check_validity([*path, root], datetime.now(UTC))
            return path
        issuer = next(
            (
                candidate
                for candidate in intermediates
                if _is_ca(candidate) and _is_issued_by(certificate, candidate)
            ),
            None,
        )
        if issuer is None:
            break
        certificate = issuer
        path.append(certificate)
    raise InvalidSnsMessage("untrusted certificate")


def confirm_subscription(subscribe_url: str) -> None:
    if not SUBSCRIBE_URL_PATTERN.fullmatch(subscribe_url):
        raise InvalidSnsMessage("unexpected subscribe URL")
    requests.get(subscribe_url, timeout=DOWNLOAD_TIMEOUT_SECONDS).raise_for_status()
