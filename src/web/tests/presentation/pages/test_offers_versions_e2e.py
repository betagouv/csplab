import re
import urllib.parse
from typing import Any

import pytest
from django.urls import reverse
from playwright.sync_api import Page, expect

CARD_LINK = re.compile(r'<h3[^>]*>\s*<a[^>]*href="[^"]*?/(\d+)/?"', re.S)
TOTAL = re.compile(r"(\d[\d\s  ]*)\s+offres?\s+d'emploi")
ISLAND_READY = "[data-offers-results] h2[data-offers-count]"
LIVE_VERSIONS = ["pages:offers_htmx", "pages:offers_mixte"]
REQUESTS: list[dict[str, Any]] = [
    {"q": "projet"},
    {"q": "projet", "teletravail": True},
    {"q": "projet", "teletravail": True, "lieu": "Île-de-France"},
    {"q": "zzzzzz"},
    {"q": "médical"},
    {"q": "infirmier(e)", "lieu": "Nouvelle-Aquitaine"},
    {"domaine": "Éducation et formation", "structure": "Fonction publique de l'État"},
    {"lieu": "Normandie"},
    {"q": "médical", "page": 2},
]


def _query(request: dict[str, Any]) -> dict[str, str]:
    return {key: "1" if value is True else str(value) for key, value in request.items()}


def _original(
    page: Page, live_server, request: dict[str, Any]
) -> tuple[list[int], int]:
    query = urllib.parse.urlencode(_query(request))
    url = f"{live_server.url}{reverse('pages:offers')}?{query}"
    html = page.request.get(url).text()
    ids = [int(found) for found in CARD_LINK.findall(html)]
    return ids, int(re.sub(r"\D", "", TOTAL.search(html).group(1)))  # type: ignore[union-attr]


def _displayed_ids(page: Page) -> list[int]:
    return [
        int(found) for found in CARD_LINK.findall(page.locator("main").inner_html())
    ]


def _fill_filters(page: Page, request: dict[str, Any]) -> None:
    if "q" in request:
        page.fill("#offers-q", request["q"])
    if "lieu" in request:
        page.select_option("#offers-lieu", request["lieu"])
    if "domaine" in request:
        page.select_option("#offers-domaine", request["domaine"])
    if "structure" in request:
        page.select_option("#offers-structure", request["structure"])
    if request.get("teletravail"):
        page.locator("label[for=offers-teletravail]").click()


@pytest.mark.e2e
@pytest.mark.parametrize("name", LIVE_VERSIONS)
@pytest.mark.parametrize("request_", REQUESTS, ids=lambda request_: str(request_))
def test_the_live_versions_show_the_same_offers_as_the_original(
    page: Page, live_server, db, name, request_
):
    expected_ids, expected_total = _original(page, live_server, request_)
    if name == "pages:offers_mixte":
        with page.expect_response("**/donnees.json"):
            page.goto(f"{live_server.url}{reverse(name)}")
        page.wait_for_timeout(300)
    else:
        page.goto(f"{live_server.url}{reverse(name)}")

    _fill_filters(page, request_)
    wanted = re.compile(rf"^\s*{expected_total} offres?\b")
    expect(page.locator("h2", has_text=wanted).first).to_be_visible()
    if request_.get("page", 1) > 1:
        page.locator(
            "nav.fr-pagination a", has_text=re.compile(rf"^\s*{request_['page']}\s*$")
        ).first.click()
        expect(
            page.locator("nav.fr-pagination a[aria-current=page]").first
        ).to_have_text(re.compile(rf"\s*{request_['page']}\s*"))

    assert _displayed_ids(page) == expected_ids


@pytest.mark.e2e
def test_the_island_takes_over_the_results_of_the_mixed_page(
    page: Page, live_server, db
):
    with page.expect_response("**/donnees.json"):
        page.goto(f"{live_server.url}{reverse('pages:offers_mixte')}")

    page.fill("#offers-q", "projet")

    expect(page.locator(ISLAND_READY)).to_contain_text("21 offres d'emploi trouvées")
    assert page.url.endswith("?q=projet")
