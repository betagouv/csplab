import logging
from collections.abc import Sequence
from urllib.parse import parse_qsl, urlencode

import sentry_sdk
from sentry_sdk.integrations import Integration
from sentry_sdk.integrations.httpx import HttpxIntegration
from sentry_sdk.integrations.logging import LoggingIntegration

from api.config import Settings

SENSITIVE_KEYS = {
    "password",
    "token",
    "secret",
    "api_key",
    "authorization",
    "username",
    "email",
    "ip_address",
}


def scrub(value: object) -> object:
    if isinstance(value, dict):
        return {
            k: "[Filtered]" if k.lower() in SENSITIVE_KEYS else scrub(v)
            for k, v in value.items()
        }
    if isinstance(value, list):
        return [scrub(v) for v in value]
    return value


def scrub_query_string(query_string: str) -> str:
    return urlencode(
        [
            (k, "[Filtered]" if k.lower() in SENSITIVE_KEYS else v)
            for k, v in parse_qsl(query_string, keep_blank_values=True)
        ]
    )


def strip_sentry_sensitive_data(event, hint):
    request = event.get("request", {})
    if "data" in request:
        request["data"] = scrub(request["data"])

    if "headers" in request:
        request["headers"] = scrub(request["headers"])

    if request.get("query_string"):
        request["query_string"] = scrub_query_string(request["query_string"])

    return event


def init_sentry(
    settings: Settings,
    integrations: Sequence[Integration] = (),
    *,
    tracing: bool,
) -> None:
    """Initializes Sentry for the API, the worker and the scripts, if a DSN is set."""
    if not settings.sentry_dsn or not str(settings.sentry_dsn).strip():
        return

    sentry_sdk.init(
        dsn=str(settings.sentry_dsn),
        integrations=[
            LoggingIntegration(level=logging.INFO, event_level=logging.ERROR),
            HttpxIntegration(),
            *integrations,
        ],
        # DO NOT associate users (ID+email+username+IP) to errors
        send_default_pii=False,
        before_send=strip_sentry_sensitive_data,
        traces_sample_rate=settings.sentry_traces_sample_rate if tracing else None,
        profiles_sample_rate=(
            settings.sentry_profiles_sample_rate if tracing else None
        ),
        before_send_transaction=strip_sentry_sensitive_data if tracing else None,
        include_local_variables=False,
        max_request_body_size="never",
    )
