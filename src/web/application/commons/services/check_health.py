import logging
import shutil
import tempfile
import time
from collections.abc import Callable
from typing import NamedTuple, cast

import boto3
from botocore.config import Config
from django.conf import settings
from django.core.cache import cache
from django.db import connection
from huey.contrib.djhuey import HUEY

from application.notifications.services.check_email_health import email_problems
from config.logger_names import LoggerName

logger = logging.getLogger(LoggerName.WEB.value)

WORKER_HEARTBEAT_CACHE_KEY = "health:worker_heartbeat"
WORKER_HEARTBEAT_MAX_AGE_SECONDS = 5 * 60
S3_TIMEOUT_SECONDS = 3
DISK_MIN_FREE_RATIO = 0.1


class HealthCheckError(Exception):
    pass


class StaleWorkerHeartbeatError(HealthCheckError):
    pass


class LowDiskSpaceError(HealthCheckError):
    pass


class EmailDeliveryError(HealthCheckError):
    pass


class HealthReport(NamedTuple):
    results: dict[str, bool]
    details: dict[str, str]


def record_worker_heartbeat() -> None:
    cache.set(WORKER_HEARTBEAT_CACHE_KEY, time.time(), timeout=None)


def _check_database() -> None:
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")


def _check_redis() -> None:
    HUEY.storage.conn.ping()


def _check_s3() -> None:
    storage = cast(
        dict[str, dict[str, str]], settings.STORAGES["candidature_documents"]
    )
    options = storage["OPTIONS"]
    client = boto3.client(
        "s3",
        endpoint_url=options["endpoint_url"],
        region_name=options["region_name"],
        aws_access_key_id=options["access_key"],
        aws_secret_access_key=options["secret_key"],
        config=Config(
            connect_timeout=S3_TIMEOUT_SECONDS,
            read_timeout=S3_TIMEOUT_SECONDS,
            retries={"max_attempts": 1},
            signature_version=options["signature_version"],
            s3={"addressing_style": options["addressing_style"]},
        ),
    )
    client.head_bucket(Bucket=options["bucket_name"])


def _check_worker() -> None:
    last_heartbeat = cache.get(WORKER_HEARTBEAT_CACHE_KEY)
    if last_heartbeat is None:
        raise StaleWorkerHeartbeatError("no heartbeat recorded")
    age = time.time() - last_heartbeat
    if age > WORKER_HEARTBEAT_MAX_AGE_SECONDS:
        raise StaleWorkerHeartbeatError(f"last heartbeat {age:.0f}s ago")


def _check_disk() -> None:
    usage = shutil.disk_usage(tempfile.gettempdir())
    if usage.free < usage.total * DISK_MIN_FREE_RATIO:
        raise LowDiskSpaceError(f"{usage.free} bytes free out of {usage.total}")


def _check_emails() -> None:
    if problems := email_problems():
        raise EmailDeliveryError(", ".join(problems))


CHECKS: dict[str, Callable[[], None]] = {
    "database": _check_database,
    "redis": _check_redis,
    "s3": _check_s3,
    "worker": _check_worker,
    "disk": _check_disk,
    "emails": _check_emails,
}


def check_health() -> HealthReport:
    report = HealthReport(results={}, details={})
    for name, check in CHECKS.items():
        try:
            check()
            report.results[name] = True
        except HealthCheckError as error:
            logger.warning("Health check %s failed: %s", name, error)
            report.results[name] = False
            report.details[name] = str(error)
        except Exception:
            logger.exception("Health check %s failed", name)
            report.results[name] = False
    return report
