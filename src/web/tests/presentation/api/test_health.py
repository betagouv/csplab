from types import SimpleNamespace
from unittest.mock import patch

import pytest
from django.core.cache import cache
from django.test import override_settings
from django.urls import reverse
from rest_framework import status

from application.commons.services.check_health import (
    WORKER_HEARTBEAT_CACHE_KEY,
    record_worker_heartbeat,
)
from infrastructure.django_apps.ingestion.models.api_log import ApiLogModel

URL = reverse("api:health")
PROBE_CREDENTIAL = "probe-credential"


@pytest.fixture(autouse=True)
def no_heartbeat():
    cache.delete(WORKER_HEARTBEAT_CACHE_KEY)


@pytest.fixture(autouse=True)
def enough_free_disk():
    with patch("shutil.disk_usage", return_value=SimpleNamespace(total=1000, free=500)):
        yield


@override_settings(HEALTHCHECK_TOKEN=PROBE_CREDENTIAL, DEPLOYED_VERSION="9c287bfa3")
def test_returns_200_when_every_check_passes(db, api_client):
    record_worker_heartbeat()

    response = api_client.get(URL, HTTP_X_HEALTHCHECK_TOKEN=PROBE_CREDENTIAL)

    assert response.status_code == status.HTTP_200_OK
    assert response.data == {
        "database": "ok",
        "redis": "ok",
        "s3": "ok",
        "worker": "ok",
        "disk": "ok",
        "emails": "ok",
        "details": {},
        "commit": "9c287bfa3",
    }


@override_settings(HEALTHCHECK_TOKEN=PROBE_CREDENTIAL, DEPLOYED_VERSION="")
def test_returns_a_null_commit_outside_scalingo(db, api_client):
    response = api_client.get(URL, HTTP_X_HEALTHCHECK_TOKEN=PROBE_CREDENTIAL)

    assert response.data["commit"] is None


@override_settings(HEALTHCHECK_TOKEN=PROBE_CREDENTIAL)
def test_returns_503_when_a_check_fails(db, api_client):
    response = api_client.get(URL, HTTP_X_HEALTHCHECK_TOKEN=PROBE_CREDENTIAL)

    assert response.status_code == status.HTTP_503_SERVICE_UNAVAILABLE
    assert response.data["worker"] == "error"
    assert response.data["details"] == {"worker": "no heartbeat recorded"}


@override_settings(HEALTHCHECK_TOKEN=PROBE_CREDENTIAL)
@pytest.mark.parametrize(
    "headers",
    [{}, {"HTTP_X_HEALTHCHECK_TOKEN": "wrong"}, {"HTTP_X_HEALTHCHECK_TOKEN": "é"}],
)
def test_rejects_a_missing_wrong_or_non_ascii_token(api_client, headers):
    response = api_client.get(URL, **headers)

    assert response.status_code == status.HTTP_403_FORBIDDEN


@override_settings(HEALTHCHECK_TOKEN="")
def test_rejects_every_request_when_no_token_is_configured(api_client):
    response = api_client.get(URL, HTTP_X_HEALTHCHECK_TOKEN="")

    assert response.status_code == status.HTTP_403_FORBIDDEN


@override_settings(HEALTHCHECK_TOKEN=PROBE_CREDENTIAL)
@pytest.mark.parametrize("credential", [PROBE_CREDENTIAL, "wrong"])
def test_does_not_write_api_logs(db, api_client, credential):
    api_client.get(URL, HTTP_X_HEALTHCHECK_TOKEN=credential)

    assert not ApiLogModel.objects.exists()


def test_other_api_routes_still_write_api_logs(db, jwt_client):
    jwt_client.get(reverse("ingestion:metiers_list"))

    assert ApiLogModel.objects.filter(path=reverse("ingestion:metiers_list")).exists()
