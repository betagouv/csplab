from types import SimpleNamespace
from unittest.mock import patch

import pytest

from api.health import DISK_MIN_FREE_RATIO

PROBE_CREDENTIAL = "probe-credential"
URL = "/health/dependencies"


@pytest.fixture
def client(monkeypatch, db_engine, test_client):
    monkeypatch.setenv("HEALTHCHECK_TOKEN", PROBE_CREDENTIAL)
    return test_client


@pytest.fixture
def redis_client():
    with patch("api.health.redis.Redis.from_url") as from_url:
        yield from_url.return_value


@pytest.fixture
def redis_ping(redis_client):
    return redis_client.__enter__.return_value.ping


@pytest.fixture
def worker_ping():
    with patch("api.health.celery_app.control.ping") as ping:
        ping.return_value = [{"celery@worker": {"ok": "pong"}}]
        yield ping


def get(client, credential=PROBE_CREDENTIAL):
    return client.get(URL, headers={"X-Healthcheck-Token": credential})


def test_returns_200_when_every_check_passes(client, redis_ping, worker_ping):
    response = get(client)

    assert response.status_code == 200
    assert response.json() == {
        "database": "ok",
        "redis": "ok",
        "worker": "ok",
        "disk": "ok",
        "commit": None,
    }


def test_returns_the_deployed_commit(monkeypatch, client, redis_ping, worker_ping):
    monkeypatch.setenv("CONTAINER_VERSION", "9c287bfa3")

    assert get(client).json()["commit"] == "9c287bfa3"


def test_closes_the_redis_connection(client, redis_client, worker_ping):
    get(client)

    redis_client.__exit__.assert_called_once()


def test_returns_503_when_no_worker_replies(client, redis_ping, worker_ping):
    worker_ping.return_value = []

    response = get(client)

    assert response.status_code == 503
    assert response.json()["worker"] == "error"


def test_skips_the_worker_ping_when_redis_is_down(client, redis_ping, worker_ping):
    redis_ping.side_effect = ConnectionError

    response = get(client)

    assert response.status_code == 503
    assert response.json() == {
        "database": "ok",
        "redis": "error",
        "worker": "error",
        "disk": "ok",
        "commit": None,
    }
    worker_ping.assert_not_called()


def test_returns_503_when_the_database_is_down(client, redis_ping, worker_ping):
    with patch("sqlalchemy.engine.Engine.connect", side_effect=ConnectionError):
        response = get(client)

    assert response.status_code == 503
    assert response.json()["database"] == "error"


def test_returns_503_when_free_disk_space_is_low(client, redis_ping, worker_ping):
    total = 1000
    with patch(
        "api.health.shutil.disk_usage",
        return_value=SimpleNamespace(total=total, free=total * DISK_MIN_FREE_RATIO / 2),
    ):
        response = get(client)

    assert response.status_code == 503
    assert response.json()["disk"] == "error"


@pytest.mark.parametrize("credential", ["", "wrong", "é".encode()])
def test_rejects_a_missing_wrong_or_non_ascii_token(client, credential):
    assert get(client, credential).status_code == 403


def test_rejects_every_request_when_no_token_is_configured(monkeypatch, test_client):
    monkeypatch.delenv("HEALTHCHECK_TOKEN", raising=False)

    assert get(test_client, "").status_code == 403
