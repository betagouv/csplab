import copy
import time
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from django.conf import settings
from django.core.cache import cache
from django.test import override_settings

from application.commons.services.check_health import (
    DISK_MIN_FREE_RATIO,
    WORKER_HEARTBEAT_CACHE_KEY,
    WORKER_HEARTBEAT_MAX_AGE_SECONDS,
    check_health,
)


@pytest.fixture(autouse=True)
def no_heartbeat():
    cache.delete(WORKER_HEARTBEAT_CACHE_KEY)


def test_worker_fails_without_heartbeat(db):
    assert check_health().results["worker"] is False


def test_worker_fails_with_a_stale_heartbeat(db):
    cache.set(
        WORKER_HEARTBEAT_CACHE_KEY,
        time.time() - WORKER_HEARTBEAT_MAX_AGE_SECONDS - 1,
        timeout=None,
    )

    assert check_health().results["worker"] is False


def test_s3_fails_when_the_bucket_is_missing(db):
    storages = copy.deepcopy(settings.STORAGES)
    storages["candidature_documents"]["OPTIONS"]["bucket_name"] = "missing-bucket"

    with override_settings(STORAGES=storages):
        assert check_health().results["s3"] is False


def test_redis_fails_when_ping_raises(db):
    with patch(
        "huey.contrib.djhuey.HUEY.storage.conn.ping", side_effect=ConnectionError
    ):
        assert check_health().results["redis"] is False


def test_database_fails_when_the_query_raises(db):
    with patch(
        "django.db.connection.cursor",
        side_effect=ConnectionError,
    ):
        assert check_health().results["database"] is False


def disk_with_free_ratio(ratio):
    total = 1000
    return patch(
        "shutil.disk_usage",
        return_value=SimpleNamespace(total=total, free=total * ratio),
    )


def test_disk_passes_with_enough_free_space(db):
    with disk_with_free_ratio(DISK_MIN_FREE_RATIO):
        assert check_health().results["disk"] is True


def test_disk_fails_when_free_space_is_low(db):
    with disk_with_free_ratio(DISK_MIN_FREE_RATIO / 2):
        assert check_health().results["disk"] is False
