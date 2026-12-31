import json

import pytest
import sentry_sdk
from fastapi import FastAPI, Request
from fastapi.testclient import TestClient
from sentry_sdk.transport import Transport

from api._sentry import sentry_init, strip_sentry_sensitive_data

FREE_TEXT = "Texte libre fictif"


class _CapturingTransport(Transport):
    def __init__(self, options: dict) -> None:
        super().__init__(options)
        self.envelopes: list = []

    def capture_envelope(self, envelope) -> None:
        self.envelopes.append(envelope)

    def events(self) -> list[dict]:
        items = [item for envelope in self.envelopes for item in envelope.items]
        events = [item.get_event() or item.get_transaction_event() for item in items]
        return [event for event in events if event is not None]


@pytest.fixture
def start_sentry():
    def start(traces_sample_rate: float) -> _CapturingTransport:
        sentry_init("http://key@127.0.0.1:9/1", traces_sample_rate, 0.0)
        client = sentry_sdk.get_client()
        transport = _CapturingTransport(client.options)
        client.transport = transport
        return transport

    with sentry_sdk.isolation_scope():
        yield start
    sentry_sdk.init(dsn="")


def _client() -> TestClient:
    app = FastAPI()

    @app.post("/failing")
    async def failing(request: Request):
        payload = await request.json()
        raise RuntimeError(f"failure with {len(payload)} key")

    @app.get("/ok")
    def ok():
        return {}

    return TestClient(app, raise_server_exceptions=False)


def test_error_event_keeps_stacktrace_without_local_variables(start_sentry):
    transport = start_sentry(0.0)

    _client().post("/failing", json={"contenu": FREE_TEXT})

    (event,) = transport.events()
    assert event["exception"]["values"][-1]["type"] == "RuntimeError"
    frames = [
        frame
        for exception in event["exception"]["values"]
        for frame in exception["stacktrace"]["frames"]
    ]
    assert frames
    assert all("vars" not in frame for frame in frames)


def test_error_event_has_no_request_body(start_sentry):
    transport = start_sentry(0.0)

    _client().post("/failing", json={"contenu": FREE_TEXT})

    (event,) = transport.events()
    assert event["request"]["url"].endswith("/failing")
    assert FREE_TEXT not in json.dumps(event, default=str)


def test_transaction_query_string_is_scrubbed(start_sentry):
    transport = start_sentry(1.0)

    _client().get("/ok", params={"email": "camille.exemple@example.com"})

    (event,) = transport.events()
    assert event["type"] == "transaction"
    assert event["request"]["query_string"] == "email=%5BFiltered%5D"
    assert "camille.exemple" not in json.dumps(event, default=str)


def test_scrubs_nested_keys_in_request_body():
    event = {
        "request": {
            "data": {
                "contact": {"email": "camille@example.com", "nom": "Exemple"},
                "pieces": [{"token": "abc", "type": "cv"}],
            }
        }
    }

    result = strip_sentry_sensitive_data(event, {})

    assert result["request"]["data"] == {
        "contact": {"email": "[Filtered]", "nom": "Exemple"},
        "pieces": [{"token": "[Filtered]", "type": "cv"}],
    }


def test_scrubs_sensitive_request_headers():
    event = {
        "request": {"headers": {"Authorization": "Bearer abc", "Accept": "text/html"}}
    }

    result = strip_sentry_sensitive_data(event, {})

    assert result["request"]["headers"] == {
        "Authorization": "[Filtered]",
        "Accept": "text/html",
    }
