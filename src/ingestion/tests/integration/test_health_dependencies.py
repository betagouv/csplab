from types import SimpleNamespace
from unittest.mock import MagicMock, patch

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


@pytest.fixture(autouse=True)
def disk_usage():
    with patch("shutil.disk_usage") as usage:
        usage.return_value = disk_with_free_ratio(0.5)
        yield usage


def disk_with_free_ratio(ratio):
    total = 1000
    return SimpleNamespace(total=total, free=total * ratio)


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


def test_pings_the_worker_on_a_new_broker_connection_each_time(
    client, redis_ping, worker_ping
):
    with patch("api.health.celery_app.connection_for_write") as connection_for_write:
        connections = [MagicMock(), MagicMock()]
        connection_for_write.side_effect = connections

        get(client)
        get(client)

    assert [call.kwargs["connection"] for call in worker_ping.call_args_list] == [
        connection.__enter__.return_value for connection in connections
    ]
    for connection in connections:
        connection.__exit__.assert_called_once()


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


@pytest.mark.parametrize(
    ("free_ratio", "status_code", "disk"),
    [(DISK_MIN_FREE_RATIO, 200, "ok"), (DISK_MIN_FREE_RATIO / 2, 503, "error")],
)
def test_checks_free_disk_space_against_the_threshold(
    client, redis_ping, worker_ping, disk_usage, free_ratio, status_code, disk
):
    disk_usage.return_value = disk_with_free_ratio(free_ratio)

    response = get(client)

    assert response.status_code == status_code
    assert response.json()["disk"] == disk


@pytest.mark.parametrize("credential", ["", "wrong", "é".encode()])
def test_rejects_a_missing_wrong_or_non_ascii_token(client, credential):
    assert get(client, credential).status_code == 403


def test_rejects_every_request_when_no_token_is_configured(monkeypatch, test_client):
    monkeypatch.delenv("HEALTHCHECK_TOKEN", raising=False)

    assert get(test_client, "").status_code == 403
