import traceback
from pathlib import Path

from ddd.domain_errors import DomainError
from rest_framework import exceptions
from rest_framework.response import Response
from rest_framework.views import exception_handler, set_rollback, status

from application.exceptions import ApplicationError
from infrastructure.authentication.session_authentication import SESSION_AUTH_SCHEME
from infrastructure.exceptions.exceptions import InfrastructureError
from infrastructure.gateways.shared.logger import LoggerService
from presentation.api.errors import AtsError, ErrorCode, ats_error_for

# Initialize specialized loggers for each layer
logger_service = LoggerService()
domain_logger = logger_service.get_logger("DOMAIN")
application_logger = logger_service.get_logger("APPLICATION")
infrastructure_logger = logger_service.get_logger("INFRASTRUCTURE")
ats_logger = logger_service.get_logger("ATS")


def custom_exception_handler(exc, context):
    # Handle our custom exceptions with layer-specific logging
    if not isinstance(exc, (DomainError, ApplicationError, InfrastructureError)):
        response = exception_handler(exc, context)
        if response is not None and _is_session_unauthorized(response):
            response["Clear-Site-Data"] = '"cache"'
        return response

    error_type = getattr(exc, "error_type", exc.__class__.__name__)

    if isinstance(exc, InfrastructureError):
        logger = infrastructure_logger
    elif isinstance(exc, ApplicationError):
        logger = application_logger
    else:
        logger = domain_logger
    logger.error(*_diagnostic(exc, error_type, context))

    status_code = getattr(exc, "status_code", status.HTTP_500_INTERNAL_SERVER_ERROR)

    return Response(
        {"status": "error", "message": "Une erreur inattendue est survenue."},
        status=status_code,
    )


def _diagnostic(exc: Exception, error_type: str, context: dict) -> tuple:
    frame = traceback.extract_tb(exc.__traceback__)[-1]
    message = "%s in %s (%s:%d, %s)"
    args: list[object] = [
        error_type,
        type(context["view"]).__name__,
        Path(frame.filename).name,
        frame.lineno,
        frame.name,
    ]
    if exc.__cause__ is not None:
        message += " caused by %s"
        args.append(type(exc.__cause__).__name__)
    return (message, *args)


def ats_exception_handler(exc, context):
    error = ats_error_for(exc)
    if error is None:
        ats_logger.error("Unhandled exception in an ATS view", exc_info=exc)
        error = AtsError(
            status.HTTP_500_INTERNAL_SERVER_ERROR,
            ErrorCode.SERVER_ERROR,
            "Une erreur inattendue est survenue.",
        )
    elif error.status in (status.HTTP_403_FORBIDDEN, status.HTTP_404_NOT_FOUND):
        ats_logger.info("%s: %s", type(exc).__name__, exc)

    # Replaces DRF's handler, which rolls back the request transaction
    # (ATOMIC_REQUESTS) when it turns an exception into a response.
    set_rollback()
    response = Response(error.body(), status=error.status)
    auth_header = getattr(exc, "auth_header", None)
    if auth_header:
        response["WWW-Authenticate"] = auth_header
    if isinstance(exc, exceptions.Throttled) and exc.wait:
        response["Retry-After"] = str(int(exc.wait))
    if _is_session_unauthorized(response):
        response["Clear-Site-Data"] = '"cache"'
    return response


def _is_session_unauthorized(response: Response) -> bool:
    return (
        response.status_code == status.HTTP_401_UNAUTHORIZED
        and response.get("WWW-Authenticate") == SESSION_AUTH_SCHEME
    )
