import copy
import time
from unittest.mock import patch

import pytest
from django.conf import settings
from django.core.cache import cache
from django.test import override_settings

from application.commons.services.check_health import (
    WORKER_HEARTBEAT_CACHE_KEY,
    WORKER_HEARTBEAT_MAX_AGE_SECONDS,
    check_health,
    record_worker_heartbeat,
)

pytestmark = pytest.mark.django_db


@pytest.fixture(autouse=True)
def no_heartbeat():
    cache.delete(WORKER_HEARTBEAT_CACHE_KEY)


def test_all_checks_pass_with_a_recent_heartbeat():
    record_worker_heartbeat()

    assert check_health() == {
        "database": True,
        "redis": True,
        "s3": True,
        "worker": True,
    }


def test_worker_fails_without_heartbeat():
    assert check_health()["worker"] is False


def test_worker_fails_with_a_stale_heartbeat():
    cache.set(
        WORKER_HEARTBEAT_CACHE_KEY,
        time.time() - WORKER_HEARTBEAT_MAX_AGE_SECONDS - 1,
        timeout=None,
    )

    assert check_health()["worker"] is False


def test_s3_fails_when_the_bucket_is_missing():
    storages = copy.deepcopy(settings.STORAGES)
    storages["candidature_documents"]["OPTIONS"]["bucket_name"] = "missing-bucket"

    with override_settings(STORAGES=storages):
        assert check_health()["s3"] is False


def test_redis_fails_when_ping_raises():
    with patch(
        "huey.contrib.djhuey.HUEY.storage.conn.ping", side_effect=ConnectionError
    ):
        assert check_health()["redis"] is False


def test_database_fails_when_the_query_raises():
    with patch(
        "application.commons.services.check_health.connection.cursor",
        side_effect=ConnectionError,
    ):
        assert check_health()["database"] is False
