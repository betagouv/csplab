import ssl

import pytest

from infrastructure.celery_app import broker_ssl_options

TLS_URL = "rediss://user:pass@host:6379"
PLAIN_URL = "redis://user:pass@host:6379"


def test_scalingo_verifies_broker_certificate():
    assert broker_ssl_options(TLS_URL, on_scalingo=True) == {
        "ssl_cert_reqs": ssl.CERT_REQUIRED
    }


@pytest.mark.parametrize("redis_url", [None, "", PLAIN_URL])
def test_scalingo_refuses_plain_redis(redis_url):
    with pytest.raises(ValueError, match="rediss://"):
        broker_ssl_options(redis_url, on_scalingo=True)


@pytest.mark.parametrize("redis_url", [None, "", PLAIN_URL])
def test_local_and_ci_allow_plain_redis(redis_url):
    assert broker_ssl_options(redis_url, on_scalingo=False) is False


def test_ssh_tunnel_skips_certificate_verification():
    assert broker_ssl_options(TLS_URL, on_scalingo=False) == {
        "ssl_cert_reqs": ssl.CERT_NONE
    }
