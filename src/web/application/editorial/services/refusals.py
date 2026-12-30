import logging

from ddd.domain_errors import DomainError
from django.core.cache import cache
from pydantic import ValidationError

from config.logger_names import LoggerName
from infrastructure.external_gateways.editorial_storage import EditorialFileRefused

logger = logging.getLogger(LoggerName.EDITORIAL.value)

REPEATED_ERROR_DELAY_SECONDS = 24 * 60 * 60
REFUSALS = (EditorialFileRefused, ValidationError, DomainError, OverflowError)


def report_refusal(key: str, message: str, *args: object) -> None:
    is_new = cache.add(
        f"editorial:error:{key}", True, timeout=REPEATED_ERROR_DELAY_SECONDS
    )
    logger.log(logging.ERROR if is_new else logging.WARNING, message, *args)


def refusal_reason(error: Exception) -> str:
    if isinstance(error, ValidationError):
        return ", ".join(
            f"{'.'.join(map(str, detail['loc']))} {detail['type']}"
            for detail in error.errors()
        )
    return str(error)
