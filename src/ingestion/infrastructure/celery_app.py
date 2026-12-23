import ssl

from celery import Celery
from celery.signals import setup_logging

from api.config import settings
from infrastructure.observability.log_config import configure_logging


def broker_ssl_options(
    redis_url: str | None, on_scalingo: bool
) -> dict[str, ssl.VerifyMode] | bool:
    is_tls = redis_url is not None and redis_url.startswith("rediss://")
    if on_scalingo:
        if not is_tls:
            raise ValueError("REDIS_URL must use rediss:// on Scalingo")
        return {"ssl_cert_reqs": ssl.CERT_REQUIRED}
    # Off Scalingo, rediss:// only goes through the SSH tunnel of
    # bin/flower_remote.sh: the certificate does not name 127.0.0.1.
    return {"ssl_cert_reqs": ssl.CERT_NONE} if is_tls else False


def create_celery_app() -> Celery:
    app = Celery("ingestion")
    app.conf.update(
        broker_url=settings.redis_url,
        broker_use_ssl=broker_ssl_options(
            settings.redis_url, on_scalingo=bool(settings.scalingo_application_id)
        ),
        result_backend=None,
        task_serializer="json",
        accept_content=["json"],
        timezone="UTC",
        enable_utc=True,
        include=["application.tasks.process_webhook"],
    )
    return app


celery_app = create_celery_app()


@setup_logging.connect
def _configure_worker_logging(**kwargs: object) -> None:
    configure_logging(settings.log_level)
