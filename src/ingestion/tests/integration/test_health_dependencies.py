from unittest.mock import patch

import pytest

PROBE_CREDENTIAL = "probe-credential"
URL = "/health/dependencies"


@pytest.fixture
def client(monkeypatch, db_engine, test_client):
    monkeypatch.setenv("HEALTHCHECK_TOKEN", PROBE_CREDENTIAL)
    return test_client


@pytest.fixture
def redis_ping():
    with patch("api.health.redis.Redis.from_url") as from_url:
        yield from_url.return_value.ping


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
    assert response.json() == {"database": "ok", "redis": "ok", "worker": "ok"}


def test_returns_503_when_no_worker_replies(client, redis_ping, worker_ping):
    worker_ping.return_value = []

    response = get(client)

    assert response.status_code == 503
    assert response.json()["worker"] == "error"


def test_skips_the_worker_ping_when_redis_is_down(client, redis_ping, worker_ping):
    redis_ping.side_effect = ConnectionError

    response = get(client)

    assert response.status_code == 503
    assert response.json() == {"database": "ok", "redis": "error", "worker": "error"}
    worker_ping.assert_not_called()


def test_returns_503_when_the_database_is_down(client, redis_ping, worker_ping):
    with patch("sqlalchemy.engine.Engine.connect", side_effect=ConnectionError):
        response = get(client)

    assert response.status_code == 503
    assert response.json()["database"] == "error"


@pytest.mark.parametrize("credential", ["", "wrong"])
def test_rejects_a_missing_or_wrong_token(client, credential):
    assert get(client, credential).status_code == 403


def test_rejects_every_request_when_no_token_is_configured(monkeypatch, test_client):
    monkeypatch.delenv("HEALTHCHECK_TOKEN", raising=False)

    assert get(test_client, "").status_code == 403
