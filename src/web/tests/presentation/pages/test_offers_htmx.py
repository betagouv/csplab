from http import HTTPStatus

import pytest
from django.test import Client
from django.urls import reverse

OFFER_ID = 3
CHANGE_CONTROLS = 4
FAVORITE_URL = f"/offres/htmx/{OFFER_ID}/favori"
HTMX_HEADERS = {"HX-Request": "true"}


@pytest.fixture
def connected(db, client: Client) -> Client:
    session = client.session
    session["candidate_name"] = "Jean Dapel"
    session.save()
    return client


def test_the_full_page_filters_by_exchanging_the_fragment(db, client: Client):
    content = client.get(reverse("pages:offers_htmx")).content.decode()

    assert 'hx-target="#offers-results"' in content
    assert 'hx-push-url="true"' in content
    assert 'hx-trigger="input changed delay:100ms"' in content
    assert content.count('hx-trigger="change"') == CHANGE_CONTROLS
    assert 'id="offers-results"' in content
    assert 'role="status"' in content


def test_a_fragment_request_returns_the_results_without_the_page(db, client: Client):
    response = client.get(
        reverse("pages:offers_htmx"), {"q": "projet"}, headers=HTMX_HEADERS
    )

    content = response.content.decode()
    assert "<html" not in content
    assert 'hx-swap-oob="innerHTML"' in content
    assert "offres d'emploi trouvées" in content
    assert "HX-Request" in response["Vary"]


def test_restoring_the_history_gets_the_full_page(db, client: Client):
    response = client.get(
        reverse("pages:offers_htmx"),
        headers={**HTMX_HEADERS, "HX-History-Restore-Request": "true"},
    )

    assert "<html" in response.content.decode()


def test_the_detail_is_a_full_page_with_its_missions(db, client: Client):
    response = client.get(reverse("pages:offer_htmx_detail", args=[OFFER_ID]))

    content = response.content.decode()
    assert response.status_code == HTTPStatus.OK
    assert "<html" in content
    assert "<h1" in content
    assert "Missions" in content
    assert f'action="{FAVORITE_URL}"' in content


def test_an_unknown_offer_is_not_found(db, client: Client):
    assert client.get("/offres/htmx/99999").status_code == HTTPStatus.NOT_FOUND


def test_a_favorite_without_connection_goes_to_the_login(db, client: Client):
    response = client.post(FAVORITE_URL)

    assert response.status_code == HTTPStatus.SEE_OTHER
    assert response["Location"] == reverse("candidate:login")


def test_a_favorite_with_htmx_without_connection_asks_for_the_login(db, client: Client):
    response = client.post(FAVORITE_URL, headers=HTMX_HEADERS)

    assert response.status_code == HTTPStatus.NO_CONTENT
    assert response["HX-Redirect"] == reverse("candidate:login")


def test_a_favorite_with_htmx_swaps_the_button_and_toggles(connected: Client):
    first = connected.post(FAVORITE_URL, headers=HTMX_HEADERS)
    second = connected.post(FAVORITE_URL, headers=HTMX_HEADERS)

    assert 'aria-pressed="true"' in first.content.decode()
    assert "<html" not in first.content.decode()
    assert 'aria-pressed="false"' in second.content.decode()
    assert connected.session["favorites"] == []


def test_a_favorite_without_javascript_redirects_back(connected: Client):
    response = connected.post(FAVORITE_URL, {"next": "/offres/htmx?q=projet&page=2"})

    assert response.status_code == HTTPStatus.SEE_OTHER
    assert response["Location"] == "/offres/htmx?q=projet&page=2"
    assert connected.session["favorites"] == [OFFER_ID]


def test_a_favorite_never_redirects_to_another_site(connected: Client):
    response = connected.post(FAVORITE_URL, {"next": "https://evil.example/"})

    assert response["Location"] == reverse("pages:offer_htmx_detail", args=[OFFER_ID])


def test_a_favorite_is_shown_as_pressed_on_the_list(connected: Client):
    first_id = connected.get(reverse("pages:offers_htmx")).context["offers"][0]["id"]
    connected.post(f"/offres/htmx/{first_id}/favori")

    content = connected.get(reverse("pages:offers_htmx")).content.decode()

    assert content.count('aria-pressed="true"') == 1
