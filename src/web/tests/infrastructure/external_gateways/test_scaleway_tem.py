from uuid import uuid4

import pytest
import responses
from django.test import override_settings
from responses import matchers

from infrastructure.external_gateways.scaleway_tem import (
    REQUEST_TIMEOUT_SECONDS,
    tem_api,
)

SECRET_KEY = str(uuid4())
DOMAIN_ID = str(uuid4())
API_URL = "https://api.scaleway.com/transactional-email/v1alpha1/regions/fr-par"


@pytest.fixture(name="api")
def api_fixture():
    with override_settings(
        SCALEWAY_TEM_ACCESS_KEY="SCWXXXXXXXXXXXXXXXXX",
        SCALEWAY_TEM_SECRET_KEY=SECRET_KEY,
        SCALEWAY_TEM_PROJECT_ID=str(uuid4()),
    ):
        yield tem_api()


@responses.activate
def test_requests_are_authenticated_and_have_a_timeout(api):
    email_id = str(uuid4())
    responses.get(
        f"{API_URL}/emails/{email_id}",
        json={"id": email_id, "status": "sent", "flags": []},
        match=[
            matchers.header_matcher({"x-auth-token": SECRET_KEY}),
            matchers.request_kwargs_matcher({"timeout": REQUEST_TIMEOUT_SECONDS}),
        ],
    )

    assert api.get_email(email_id=email_id).status == "sent"


@responses.activate
def test_reads_every_page(api):
    pages = {1: [{"id": "1"}], 2: [{"id": "2"}], 3: []}
    for page, blocklists in pages.items():
        responses.get(
            f"{API_URL}/blocklists",
            json={"blocklists": blocklists},
            match=[
                matchers.query_param_matcher(
                    {"domain_id": DOMAIN_ID, "page": page}, strict_match=False
                )
            ],
        )

    result = api.list_blocklists_all(domain_id=DOMAIN_ID)

    assert [blocklist.id for blocklist in result] == ["1", "2"]
