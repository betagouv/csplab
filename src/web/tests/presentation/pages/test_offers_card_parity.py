import re
from http import HTTPStatus

import pytest
from django.test import Client
from django.urls import reverse

from tests.presentation.pages.offer_card_expected import (
    EXPECTED_SIGNATURE,
    first_card_signature,
)

PAGES = ["pages:offers", "pages:offers_htmx", "pages:offers_mixte"]
OFFERS_PER_PAGE = 10
GRID_ITEM = re.compile(r'<li class="fr-col-12 fr-col-lg-6">')


def _html(client: Client, name: str, **params) -> str:
    response = client.get(reverse(name), params)
    assert response.status_code == HTTPStatus.OK
    return response.content.decode()


@pytest.mark.parametrize("name", PAGES)
def test_the_first_card_has_the_same_dsfr_structure_on_the_three_pages(
    db, client: Client, name
):
    assert first_card_signature(_html(client, name)) == EXPECTED_SIGNATURE


@pytest.mark.parametrize("name", PAGES)
def test_the_cards_are_in_a_two_column_grid(db, client: Client, name):
    assert len(GRID_ITEM.findall(_html(client, name))) == OFFERS_PER_PAGE


@pytest.mark.parametrize("name", PAGES)
def test_the_list_header_has_the_alert_bell_and_the_rss_button(
    db, client: Client, name
):
    html = _html(client, name, q="projet")

    assert re.search(r"<a [^>]*data-drawer-open[^>]*>\s*Créer une alerte", html, re.S)
    assert "alert" in html.split("Créer une alerte")[0].rsplit("<a ", 1)[-1]
    assert re.search(r"<button[^>]*>\s*Flux RSS\s*</button>", html, re.S)


@pytest.mark.parametrize("name", PAGES)
def test_the_bell_carries_the_current_search(db, client: Client, name):
    html = _html(client, name, q="projet", lieu="Normandie")

    link = html.split("Créer une alerte")[0].rsplit("<a ", 1)[-1]
    assert "creation=1" in link
    assert "q=projet" in link
    assert "lieu=Normandie" in link
