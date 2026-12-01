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
        infrastructure_logger.error("%s: %s", error_type, exc.message)
    elif isinstance(exc, ApplicationError):
        application_logger.error("%s: %s", error_type, exc.message)
    elif isinstance(exc, DomainError):
        domain_logger.error("%s: %s", error_type, exc.message)
    else:
        # Fallback logger for other custom exceptions
        domain_logger.error("UNKNOWN_TYPE::%s: %s", error_type, exc.message)

    status_code = getattr(exc, "status_code", status.HTTP_500_INTERNAL_SERVER_ERROR)

    response_data = {
        "status": "error",
        "message": exc.message,
        "type": error_type,
    }

    # Add details if they exist
    if hasattr(exc, "details") and exc.details:
        response_data["details"] = exc.details

    return Response(response_data, status=status_code)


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
