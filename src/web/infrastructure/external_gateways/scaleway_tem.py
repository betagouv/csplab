from collections.abc import Mapping
from typing import Any

import requests
from django.conf import settings
from scaleway import Client
from scaleway.tem.v1alpha1 import TemV1Alpha1API

REQUEST_TIMEOUT_SECONDS = 10


class TemApi(TemV1Alpha1API):
    # The SDK sends its requests without a timeout and offers no way to set one.
    def _request(
        self,
        method: str,
        path: str,
        params: Mapping[str, Any] | None = None,
        headers: Mapping[str, str] | None = None,
        body: Any = None,
    ) -> requests.Response:
        return requests.request(
            method,
            f"{self.client.api_url}{path}",
            params=params,
            headers={
                "accept": "application/json",
                "user-agent": self.client.user_agent,
                "x-auth-token": self.client.secret_key or "",
                **(headers or {}),
            },
            json=body,
            timeout=REQUEST_TIMEOUT_SECONDS,
        )


def tem_api() -> TemApi:
    return TemApi(
        Client(
            access_key=settings.SCALEWAY_TEM_ACCESS_KEY,
            secret_key=settings.SCALEWAY_TEM_SECRET_KEY,
            default_project_id=settings.SCALEWAY_TEM_PROJECT_ID,
            default_region="fr-par",
        )
    )
