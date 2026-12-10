import json
import re
import unicodedata
from http import HTTPStatus

import pytest
from django.test import Client
from django.urls import reverse

from presentation.pages.stub_offers import OFFERS

CARD_LINK = re.compile(r'<h3[^>]*>\s*<a href="/offres(?:/htmx|/mixte)?/(\d+)"')
PER_PAGE = 10
HTMX_HEADERS = {"HX-Request": "true"}
REQUESTS = [
    {},
    {"q": "projet", "teletravail": "1"},
    {"q": "projet", "teletravail": "1", "page": "2"},
    {"q": "projet", "page": "3"},
    {"q": "projet", "teletravail": "1", "lieu": "Île-de-France"},
    {"q": "zzzzzz"},
    {"q": "médical"},
    {"q": "médical", "page": "2"},
    {"q": "infirmier(e)"},
    {"q": "Infirmière", "lieu": "Nouvelle-Aquitaine"},
    {"q": "chef projet", "structure": "Fonction publique de l'État"},
    {"domaine": "Éducation et formation", "structure": "Fonction publique de l'État"},
    {"lieu": "Normandie", "page": "2"},
]


def _ids(response) -> list[int]:
    return [int(found) for found in CARD_LINK.findall(response.content.decode())]


def _plain(text: str) -> str:
    text = re.sub(r"\((?:e|s|es)\)", "", text.lower())
    return "".join(
        char
        for char in unicodedata.normalize("NFD", text)
        if not unicodedata.combining(char)
    )


def _expected_ids(params: dict[str, str]) -> list[int]:
    words = _plain(params.get("q", "")).split()
    chosen = [
        offer
        for offer in sorted(OFFERS, key=lambda offer: offer["since"], reverse=True)
        if all(
            word.rstrip("es") in _plain(f"{offer['title']} {offer['domain']}")
            for word in words
        )
        and params.get("lieu", offer["region"]) == offer["region"]
        and params.get("domaine", offer["domain"]) == offer["domain"]
        and params.get("structure", offer["versant"]) == offer["versant"]
        and (params.get("teletravail") != "1" or offer["telework"])
    ]
    return [offer["id"] for offer in chosen]


def _page(ids: list[int], params: dict[str, str]) -> list[int]:
    start = (int(params.get("page", "1")) - 1) * PER_PAGE
    return ids[start : start + PER_PAGE]


@pytest.mark.parametrize("params", REQUESTS, ids=lambda params: str(params))
def test_the_three_versions_show_the_same_offers_for_the_same_request(
    db, client: Client, params
):
    original = client.get(reverse("pages:offers"), params)
    htmx_page = client.get(reverse("pages:offers_htmx"), params)
    htmx_fragment = client.get(
        reverse("pages:offers_htmx"), params, headers=HTMX_HEADERS
    )
    mixte = client.get(reverse("pages:offers_mixte"), params)

    expected = _page(_expected_ids(params), params)
    assert _ids(original) == expected
    assert _ids(htmx_page) == expected
    assert _ids(htmx_fragment) == expected
    assert _ids(mixte) == expected
    totals = {response.context["total"] for response in (original, htmx_page, mixte)}
    assert totals == {len(_expected_ids(params))}


def test_the_journey_of_the_comparison_has_the_announced_totals(db, client: Client):
    journey = [
        ({"q": "projet"}, 21),
        ({"q": "projet", "teletravail": "1"}, 11),
        ({"q": "projet", "teletravail": "1", "lieu": "Île-de-France"}, 1),
    ]

    for params, total in journey:
        for name in ("pages:offers", "pages:offers_htmx", "pages:offers_mixte"):
            assert client.get(reverse(name), params).context["total"] == total


@pytest.mark.parametrize("params", REQUESTS, ids=lambda params: str(params))
def test_the_data_of_the_island_gives_the_same_offers_as_the_server(
    db, client: Client, params
):
    data = json.loads(client.get(reverse("pages:offers_mixte_data")).content)
    words = _plain(params.get("q", "")).split()
    chosen = [
        offer["id"]
        for offer in data
        if all(word.rstrip("es") in offer["haystack"] for word in words)
        and params.get("lieu", offer["region"]) == offer["region"]
        and params.get("domaine", offer["domain"]) == offer["domain"]
        and params.get("structure", offer["versant"]) == offer["versant"]
        and (params.get("teletravail") != "1" or offer["telework"])
    ]

    server = client.get(reverse("pages:offers_mixte"), params)

    assert _page(chosen, params) == _ids(server)
    assert len(chosen) == server.context["total"]


@pytest.mark.parametrize(
    "name", ["pages:offers_htmx", "pages:offers_mixte", "pages:offers"]
)
def test_every_version_answers_ok_without_a_query(db, client: Client, name):
    assert client.get(reverse(name)).status_code == HTTPStatus.OK
