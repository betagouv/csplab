import logging
import secrets
import shutil
import tempfile
from collections.abc import Callable

import redis
from fastapi import APIRouter, Depends, Header, HTTPException, Request, status
from fastapi.responses import JSONResponse
from sqlalchemy import text

from api.config import get_settings
from infrastructure.celery_app import celery_app

logger = logging.getLogger(__name__)

TIMEOUT_SECONDS = 2
DISK_MIN_FREE_RATIO = 0.1

health_router = APIRouter()


class NoWorkerReplyError(Exception):
    pass


class LowDiskSpaceError(Exception):
    pass


def verify_healthcheck_token(x_healthcheck_token: str = Header(default="")) -> None:
    expected = get_settings().healthcheck_token
    if not expected or not secrets.compare_digest(
        x_healthcheck_token.encode(), expected.encode()
    ):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN)


def _check_database(request: Request) -> None:
    with request.app.state.container.db_engine().connect() as connection:
        connection.execute(text("SELECT 1"))


def _check_redis(request: Request) -> None:
    with redis.Redis.from_url(
        get_settings().redis_url or "",
        socket_timeout=TIMEOUT_SECONDS,
        socket_connect_timeout=TIMEOUT_SECONDS,
    ) as client:
        client.ping()


def _check_worker(request: Request) -> None:
    with celery_app.connection_for_write() as connection:
        if not celery_app.control.ping(timeout=TIMEOUT_SECONDS, connection=connection):
            raise NoWorkerReplyError


def _check_disk(request: Request) -> None:
    usage = shutil.disk_usage(tempfile.gettempdir())
    if usage.free < usage.total * DISK_MIN_FREE_RATIO:
        raise LowDiskSpaceError(f"{usage.free} bytes free out of {usage.total}")


def _passes(check: Callable[[Request], None], request: Request) -> bool:
    try:
        check(request)
        return True
    except Exception:
        logger.exception("Health check %s failed", check.__name__)
        return False


@health_router.get(
    "/health/dependencies", dependencies=[Depends(verify_healthcheck_token)]
)
def health_dependencies(request: Request) -> JSONResponse:
    results = {
        "database": _passes(_check_database, request),
        "redis": _passes(_check_redis, request),
    }
    results["worker"] = results["redis"] and _passes(_check_worker, request)
    results["disk"] = _passes(_check_disk, request)
    return JSONResponse(
        {
            **{name: "ok" if healthy else "error" for name, healthy in results.items()},
            "commit": get_settings().container_version,
        },
        status_code=status.HTTP_200_OK
        if all(results.values())
        else status.HTTP_503_SERVICE_UNAVAILABLE,
    )
