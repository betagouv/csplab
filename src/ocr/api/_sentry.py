import logging
from urllib.parse import parse_qsl, urlencode

import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration
from sentry_sdk.integrations.httpx import HttpxIntegration
from sentry_sdk.integrations.logging import LoggingIntegration
from sentry_sdk.integrations.starlette import StarletteIntegration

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


sentry_logging = LoggingIntegration(
    level=logging.INFO,  # Capture info and above as breadcrumbs.
    event_level=logging.ERROR,  # Send errors as events.
)


def sentry_init(dsn, traces_sample_rate, profiles_sample_rate):
    sentry_sdk.init(
        dsn=dsn,
        integrations=[
            sentry_logging,
            HttpxIntegration(),
            StarletteIntegration(),
            FastApiIntegration(),
        ],
        # Set traces_sample_rate to 1.0 to capture 100%
        # of transactions for performance monitoring.
        # We recommend adjusting this value in production.
        traces_sample_rate=traces_sample_rate,
        # To set a uniform sample rate
        # Set profiles_sample_rate to 1.0 to profile 100%
        # of sampled transactions.
        # We recommend adjusting this value in production
        profiles_sample_rate=profiles_sample_rate,
        # DO NOT Associate users (ID+email+username+IP) to errors
        # set send_default_pii to False
        send_default_pii=False,
        # Filter out sensitive data in request
        before_send=strip_sentry_sensitive_data,
        before_send_transaction=strip_sentry_sensitive_data,
        include_local_variables=False,
        max_request_body_size="never",
    )
