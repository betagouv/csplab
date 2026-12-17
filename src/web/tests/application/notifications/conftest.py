import json
from collections.abc import Iterator
from unittest.mock import MagicMock, patch

import pytest
import requests
from django.test import override_settings
from huey.contrib.djhuey import HUEY

SCALEWAY_SETTINGS = {
    "EMAIL_BACKEND": "anymail.backends.scaleway.EmailBackend",
    "ANYMAIL": {
        "SCALEWAY_SECRET_KEY": "test-secret-key",
        "SCALEWAY_PROJECT_ID": "test-project-id",
    },
}


def scaleway_response(status_code: int, payload: dict) -> requests.Response:
    response = requests.Response()
    response.status_code = status_code
    response._content = json.dumps(payload).encode()
    response.headers["Content-Type"] = "application/json"
    return response


@pytest.fixture
def scaleway_api() -> Iterator[MagicMock]:
    with (
        override_settings(**SCALEWAY_SETTINGS),
        patch("requests.Session.request") as request,
    ):
        yield request


def accepted(recipient: str, scaleway_email_id) -> dict:
    return {
        "emails": [
            {"id": str(scaleway_email_id), "mail_rcpt": recipient, "status": "new"}
        ]
    }


@pytest.fixture
def huey_immediate() -> Iterator[None]:
    HUEY.immediate = True
    yield
    HUEY.immediate = False


@pytest.fixture
def tem_api() -> Iterator[MagicMock]:
    with patch(
        "infrastructure.external_gateways.scaleway_tem.TemV1Alpha1API"
    ) as api_class:
        yield api_class.return_value
