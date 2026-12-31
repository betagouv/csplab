import json
from unittest.mock import patch

import pytest
import sentry_sdk
from celery import Celery
from fastapi import FastAPI, Request
from fastapi.testclient import TestClient
from sentry_sdk.integrations.celery import CeleryIntegration
from sentry_sdk.integrations.fastapi import FastApiIntegration
from sentry_sdk.integrations.starlette import StarletteIntegration
from sentry_sdk.transport import Transport

from api.config import Settings
from infrastructure.observability.sentry import (
    init_sentry,
    scrub,
    strip_sentry_sensitive_data,
)

DSN = "https://key@example.com/123"
FREE_TEXT = "Texte libre fictif"


class TestScrub:
    def test_filters_sensitive_keys(self):
        data = {"password": "secret", "token": "abc", "name": "Alice"}
        result = scrub(data)
        assert result["password"] == "[Filtered]"
        assert result["token"] == "[Filtered]"
        assert result["name"] == "Alice"

    def test_filtering_is_case_insensitive(self):
        data = {"Authorization": "Bearer token", "Content-Type": "application/json"}
        result = scrub(data)
        assert result["Authorization"] == "[Filtered]"
        assert result["Content-Type"] == "application/json"

    def test_empty_dict(self):
        assert scrub({}) == {}

    def test_no_sensitive_keys(self):
        data = {"foo": "bar", "baz": 42}
        assert scrub(data) == {"foo": "bar", "baz": 42}

    def test_filters_nested_keys(self):
        data = {
            "contact": {"email": "camille@example.com", "nom": "Exemple"},
            "pieces": [{"token": "abc", "type": "cv"}],
        }
        assert scrub(data) == {
            "contact": {"email": "[Filtered]", "nom": "Exemple"},
            "pieces": [{"token": "[Filtered]", "type": "cv"}],
        }


class TestStripSentrySensitiveData:
    def test_scrubs_request_data(self):
        event = {"request": {"data": {"password": "secret", "username": "alice"}}}
        result = strip_sentry_sensitive_data(event, {})
        assert result["request"]["data"]["password"] == "[Filtered]"
        assert result["request"]["data"]["username"] == "[Filtered]"

    def test_scrubs_request_headers(self):
        event = {
            "request": {
                "headers": {
                    "Authorization": "Bearer token",
                    "Accept": "application/json",
                }
            }
        }
        result = strip_sentry_sensitive_data(event, {})
        assert result["request"]["headers"]["Authorization"] == "[Filtered]"
        assert result["request"]["headers"]["Accept"] == "application/json"

    def test_scrubs_query_string(self):
        event = {"request": {"query_string": "Email=jean%40example.org&page=2&q="}}
        result = strip_sentry_sensitive_data(event, {})
        assert result["request"]["query_string"] == "Email=%5BFiltered%5D&page=2&q="

    def test_ignores_non_dict_request_data(self):
        event = {"request": {"data": "raw-body-string"}}
        result = strip_sentry_sensitive_data(event, {})
        assert result["request"]["data"] == "raw-body-string"

    def test_handles_event_without_request(self):
        event = {"level": "error"}
        result = strip_sentry_sensitive_data(event, {})
        assert result == {"level": "error"}


@patch("infrastructure.observability.sentry.sentry_sdk.init")
class TestInitSentry:
    def test_does_nothing_without_dsn(self, mock_sentry_init):
        init_sentry(Settings(sentry_dsn=None), tracing=True)

        mock_sentry_init.assert_not_called()

    def test_filters_sensitive_data_and_adds_given_integrations(self, mock_sentry_init):
        celery_integration = CeleryIntegration()

        init_sentry(Settings(sentry_dsn=DSN), [celery_integration], tracing=False)

        kwargs = mock_sentry_init.call_args.kwargs
        assert kwargs["dsn"] == DSN
        assert kwargs["send_default_pii"] is False
        assert kwargs["before_send"] is strip_sentry_sensitive_data
        assert celery_integration in kwargs["integrations"]

    def test_enables_tracing_with_configured_sample_rates(self, mock_sentry_init):
        settings = Settings(
            sentry_dsn=DSN,
            sentry_traces_sample_rate=0.2,
            sentry_profiles_sample_rate=0.3,
        )

        init_sentry(settings, tracing=True)

        kwargs = mock_sentry_init.call_args.kwargs
        assert kwargs["traces_sample_rate"] == 0.2
        assert kwargs["profiles_sample_rate"] == 0.3
        assert kwargs["before_send_transaction"] is strip_sentry_sensitive_data

    def test_disables_tracing_for_scripts(self, mock_sentry_init):
        init_sentry(Settings(sentry_dsn=DSN), tracing=False)

        kwargs = mock_sentry_init.call_args.kwargs
        assert kwargs["traces_sample_rate"] is None
        assert kwargs["profiles_sample_rate"] is None
        assert kwargs["before_send_transaction"] is None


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
    def start(
        *integrations, tracing: bool = True, traces_sample_rate: float = 0.0
    ) -> _CapturingTransport:
        settings = Settings(
            sentry_dsn="http://key@127.0.0.1:9/1",
            sentry_traces_sample_rate=traces_sample_rate,
            sentry_profiles_sample_rate=0.0,
        )
        init_sentry(settings, integrations, tracing=tracing)
        client = sentry_sdk.get_client()
        transport = _CapturingTransport(client.options)
        client.transport = transport
        return transport

    with sentry_sdk.isolation_scope():
        yield start
    sentry_sdk.init(dsn="")


def _assert_error_is_usable_without_local_variables(event: dict) -> None:
    exception = event["exception"]["values"][-1]
    assert exception["type"] == "RuntimeError"
    frames = [
        frame
        for value in event["exception"]["values"]
        for frame in value["stacktrace"]["frames"]
    ]
    assert frames
    assert all("vars" not in frame for frame in frames)


class TestSentEvents:
    @staticmethod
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

    def test_api_error_has_no_request_body_nor_local_variables(self, start_sentry):
        transport = start_sentry(StarletteIntegration(), FastApiIntegration())

        self._client().post("/failing", json={"contenu": FREE_TEXT})

        (event,) = transport.events()
        _assert_error_is_usable_without_local_variables(event)
        assert event["request"]["url"].endswith("/failing")
        assert FREE_TEXT not in json.dumps(event, default=str)

    def test_api_transaction_query_string_is_scrubbed(self, start_sentry):
        transport = start_sentry(
            StarletteIntegration(), FastApiIntegration(), traces_sample_rate=1.0
        )

        self._client().get("/ok", params={"email": "camille.exemple@example.com"})

        (event,) = transport.events()
        assert event["type"] == "transaction"
        assert event["request"]["query_string"] == "email=%5BFiltered%5D"
        assert "camille.exemple" not in json.dumps(event, default=str)

    def test_worker_error_keeps_tags_without_local_variables(self, start_sentry):
        transport = start_sentry(CeleryIntegration())

        @Celery("test-sentry", set_as_current=False).task
        def failing(contenu: str) -> None:
            sentry_sdk.set_tags({"webhook_id": "w-1", "reference": "2024-REF-001"})
            raise RuntimeError("failure")

        failing.apply(args=[FREE_TEXT])

        (event,) = transport.events()
        _assert_error_is_usable_without_local_variables(event)
        assert event["tags"]["webhook_id"] == "w-1"
        assert event["tags"]["reference"] == "2024-REF-001"
        assert FREE_TEXT not in json.dumps(event, default=str)

    def test_script_error_has_no_local_variables(self, start_sentry):
        transport = start_sentry(tracing=False)
        contenu = FREE_TEXT

        try:
            raise RuntimeError("failure")
        except RuntimeError as exc:
            sentry_sdk.capture_exception(exc)

        (event,) = transport.events()
        _assert_error_is_usable_without_local_variables(event)
        assert contenu not in json.dumps(event, default=str)
