import json
from http import HTTPStatus

import pytest
from django.test import Client
from django.urls import reverse

from presentation.pages.stub_offers import OFFERS

OFFER_ID = 3
FAVORITE_URL = f"/offres/mixte/{OFFER_ID}/favori"
JSON_HEADERS = {"Accept": "application/json"}
DATA_KEYS = {
    "id",
    "title",
    "domain",
    "region",
    "place",
    "versant",
    "badge",
    "employer",
    "since",
    "since_label",
    "telework",
    "haystack",
}
MAX_AGE = 300


@pytest.fixture
def connected(db, client: Client) -> Client:
    session = client.session
    session["candidate_name"] = "Jean Dapel"
    session.save()
    return client


def test_the_page_carries_the_mount_point_of_the_island(db, client: Client):
    content = client.get(reverse("pages:offers_mixte")).content.decode()

    assert 'data-json-url="/offres/mixte/donnees.json"' in content
    assert 'data-detail-url-template="/offres/mixte/0"' in content
    assert 'data-favorite-url-template="/offres/mixte/0/favori"' in content
    assert f'data-login-url="{reverse("candidate:login")}"' in content
    assert 'data-per-page="10"' in content
    assert "data-csrf-token=" in content
    assert "data-offers-form" in content
    assert "data-offers-results" in content
    assert "data-offers-count" in content
    assert 'aria-live="polite"' in content
    for field in ("q", "lieu", "domaine", "structure", "teletravail"):
        assert f'id="offers-{field}"' in content


def test_the_page_lists_the_favorites_for_the_island(connected: Client):
    connected.post(FAVORITE_URL)

    content = connected.get(reverse("pages:offers_mixte")).content.decode()

    assert '<script id="offers-mixte-favorites" type="application/json">[3]' in content


def test_the_data_are_all_the_offers_sorted_and_cacheable(db, client: Client):
    response = client.get(reverse("pages:offers_mixte_data"))

    data = json.loads(response.content)
    assert response["Content-Type"] == "application/json"
    assert f"max-age={MAX_AGE}" in response["Cache-Control"]
    assert "public" in response["Cache-Control"]
    assert "Vary" not in response or "Cookie" not in response["Vary"]
    assert len(data) == len(OFFERS)
    assert all(set(offer) == DATA_KEYS for offer in data)
    assert [offer["since"] for offer in data] == sorted(
        (offer["since"] for offer in data), reverse=True
    )
    assert data[0]["since_label"].endswith("2026")


def test_the_data_do_not_depend_on_the_session(db, connected: Client, client: Client):
    anonymous = Client().get(reverse("pages:offers_mixte_data")).content

    assert connected.get(reverse("pages:offers_mixte_data")).content == anonymous


def test_the_haystack_is_normalized_like_the_server_search(db, client: Client):
    data = json.loads(client.get(reverse("pages:offers_mixte_data")).content)

    medical = next(offer for offer in data if offer["domain"].startswith("Médical"))
    assert "medical et paramedical" in medical["haystack"]
    assert "(e)" not in medical["haystack"]


def test_the_detail_is_a_full_page(db, client: Client):
    response = client.get(reverse("pages:offer_mixte_detail", args=[OFFER_ID]))

    assert response.status_code == HTTPStatus.OK
    assert "<html" in response.content.decode()
    assert "Missions" in response.content.decode()


def test_a_json_favorite_without_connection_gives_the_login_url(db, client: Client):
    response = client.post(FAVORITE_URL, headers=JSON_HEADERS)

    assert response.status_code == HTTPStatus.UNAUTHORIZED
    assert response.json() == {"login_url": reverse("candidate:login")}


def test_a_json_favorite_toggles(connected: Client):
    first = connected.post(FAVORITE_URL, headers=JSON_HEADERS)
    second = connected.post(FAVORITE_URL, headers=JSON_HEADERS)

    assert first.json() == {"pressed": True}
    assert second.json() == {"pressed": False}


def test_a_favorite_without_javascript_redirects_back(connected: Client):
    response = connected.post(FAVORITE_URL, {"next": "/offres/mixte?page=2"})

    assert response.status_code == HTTPStatus.SEE_OTHER
    assert response["Location"] == "/offres/mixte?page=2"
    assert connected.session["favorites"] == [OFFER_ID]


def test_a_favorite_without_javascript_and_without_connection_goes_to_the_login(
    db, client: Client
):
    response = client.post(FAVORITE_URL)

    assert response.status_code == HTTPStatus.SEE_OTHER
    assert response["Location"] == reverse("candidate:login")
