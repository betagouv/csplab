import json
from uuid import uuid4

import pytest
import sentry_sdk
from django.core.signals import request_finished, request_started
from django.core.wsgi import get_wsgi_application
from django.db import close_old_connections
from django.http import HttpRequest, HttpResponse
from django.test import RequestFactory, override_settings
from django.urls import include, path, reverse
from django.views.decorators.csrf import csrf_exempt
from sentry_sdk.transport import Transport

from config.settings._sentry import sentry_init, strip_sentry_sensitive_data


@csrf_exempt
def _failing_view(request: HttpRequest) -> HttpResponse:
    raise RuntimeError("failure")


urlpatterns = [
    path("", include("presentation.pages.urls")),
    path("failing/", _failing_view),
]

_URL_CONF = "tests.config.test_sentry"


class _CapturingTransport(Transport):
    def __init__(self, options: dict) -> None:
        super().__init__(options)
        self.envelopes: list = []

    def capture_envelope(self, envelope) -> None:
        self.envelopes.append(envelope)


@pytest.fixture
def init_sentry():
    def init(traces_sample_rate: float) -> _CapturingTransport:
        sentry_init("http://key@127.0.0.1:9/1", traces_sample_rate, 0.0)
        client = sentry_sdk.get_client()
        transport = _CapturingTransport(client.options)
        client.transport = transport
        return transport

    # Same as django.test.Client: an earlier test may have left a connection open.
    request_started.disconnect(close_old_connections)
    request_finished.disconnect(close_old_connections)
    yield init
    request_started.connect(close_old_connections)
    request_finished.connect(close_old_connections)
    sentry_sdk.init(dsn="")


def _start_response(status, headers, exc_info=None):
    return lambda data: None


def _call(request) -> None:
    response = get_wsgi_application()(request.environ, _start_response)
    b"".join(response)
    response.close()


def _sent_events(transport: _CapturingTransport) -> list[dict]:
    sentry_sdk.flush()
    events = []
    for envelope in transport.envelopes:
        for item in envelope.items:
            event = item.get_event() or item.get_transaction_event()
            if event is not None:
                events.append(event)
    return events


@override_settings(ROOT_URLCONF=_URL_CONF)
def test_error_event_has_no_local_variables(init_sentry):
    transport = init_sentry(0.0)

    _call(RequestFactory().get("/failing/"))

    (event,) = _sent_events(transport)
    frames = [
        frame
        for exception in event["exception"]["values"]
        for frame in exception["stacktrace"]["frames"]
    ]
    assert frames
    assert all("vars" not in frame for frame in frames)


@override_settings(ROOT_URLCONF=_URL_CONF)
def test_error_event_has_no_request_body(init_sentry):
    transport = init_sentry(0.0)

    _call(RequestFactory().post("/failing/", {"contenu": "Texte libre fictif"}))

    (event,) = _sent_events(transport)
    assert "Texte libre fictif" not in json.dumps(event, default=str)


def test_transaction_query_string_is_scrubbed(init_sentry):
    transport = init_sentry(1.0)
    url = reverse(
        "recruteur:organisme_parametres_agents_recherche",
        kwargs={"organisme_uuid": uuid4()},
    )

    _call(RequestFactory().get(url, {"email": "camille.exemple@example.com"}))

    (event,) = _sent_events(transport)
    assert event["type"] == "transaction"
    assert "camille.exemple" not in json.dumps(event, default=str)


def test_scrubs_nested_keys_in_request_body():
    event = {
        "request": {
            "data": {
                "candidat": {"email": "jean@example.com", "nom": "Dupont"},
                "pieces": [{"token": "abc", "type": "cv"}],
            }
        }
    }

    result = strip_sentry_sensitive_data(event, {})

    assert result["request"]["data"] == {
        "candidat": {"email": "[Filtered]", "nom": "Dupont"},
        "pieces": [{"token": "[Filtered]", "type": "cv"}],
    }


def test_scrubs_sensitive_keys_in_query_string():
    event = {"request": {"query_string": "Email=jean%40example.org&page=2&q="}}

    result = strip_sentry_sensitive_data(event, {})

    assert result["request"]["query_string"] == "Email=%5BFiltered%5D&page=2&q="


def test_scrubs_sensitive_request_headers():
    event = {
        "request": {"headers": {"Authorization": "Bearer abc", "Accept": "text/html"}}
    }

    result = strip_sentry_sensitive_data(event, {})

    assert result["request"]["headers"] == {
        "Authorization": "[Filtered]",
        "Accept": "text/html",
    }


def test_leaves_non_dict_body_untouched():
    event = {"request": {"data": "raw"}}

    result = strip_sentry_sensitive_data(event, {})

    assert result["request"]["data"] == "raw"
