from unittest.mock import patch

from django.urls import reverse
from rest_framework import status

from infrastructure.factories.ingestion.source_django_factory import (
    SourceDjangoFactory,
)

URL = reverse("ingestion:sources_list")

NOMBRE_REQUETES_ATTENDU = (
    1  # service: list_sources()
    + 2  # logging: DJ tries an UPDATE (manually-assigned pk) then falls back to INSERT
)


def test_unauthenticated_returns_401(api_client):
    response = api_client.get(URL)
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_jwt_auth_returns_401(jwt_client):
    response = jwt_client.get(URL)
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_invalid_api_key_returns_401(api_client):
    api_client.credentials(HTTP_AUTHORIZATION="Api-Key wrong-key")
    response = api_client.get(URL)
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_empty_list(api_key_client):
    response = api_key_client.get(URL)

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == []


def test_returns_all_sources_ordered_by_slug(api_key_client):
    SourceDjangoFactory(slug="b-source")
    SourceDjangoFactory(slug="a-source")

    response = api_key_client.get(URL)

    assert response.status_code == status.HTTP_200_OK
    assert [source["slug"] for source in response.json()] == ["a-source", "b-source"]


def test_response_matches_db_record_field_by_field(api_key_client):
    source = SourceDjangoFactory()

    response = api_key_client.get(URL)

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == [
        {
            "source_id": str(source.source_id),
            "slug": source.slug,
            "type": source.type,
            "client_id_front": source.client_id_front,
            "client_id_back": source.client_id_back,
            "base_url_front": source.base_url_front,
            "base_url_back": source.base_url_back,
        }
    ]


def test_returns_500_on_error(api_key_client):
    with patch(
        "presentation.ingestion.views.sources.list_sources",
        side_effect=Exception("db error"),
    ):
        response = api_key_client.get(URL)

    assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR


def test_does_not_trigger_n_plus_one_queries(api_key_client, django_assert_num_queries):
    SourceDjangoFactory.create_batch(5)

    with django_assert_num_queries(NOMBRE_REQUETES_ATTENDU):
        response = api_key_client.get(URL)

    assert response.status_code == status.HTTP_200_OK
