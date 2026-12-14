# ruff: noqa: E501
import re
import urllib.parse
from typing import Any

import pytest
from django.urls import reverse
from playwright.sync_api import Page, ViewportSize, expect

from tests.presentation.pages.offer_card_expected import (
    EXPECTED_SIGNATURE,
    Node,
    normalize,
)

VERSIONS = {
    "originale": "pages:offers",
    "htmx": "pages:offers_htmx",
    "mixte": "pages:offers_mixte",
}
DESKTOP: ViewportSize = {"width": 1280, "height": 900}
MOBILE: ViewportSize = {"width": 400, "height": 800}
LOGIN_PATH = "/candidate/connexion/franceconnect"
CARD = ".csplab-offer-card, .csplab-offer"
TOLERANCE_PX = 1
MIN_TITLE_LINES = 2
MIN_TOUCH_PX = 44
MAX_ICON_BUTTON_PX = 64
FIRST_CARD_TREE = """
(selector) => {
  const tree = (el) => [
    el.tagName.toLowerCase(), [...el.classList], [...el.children].map(tree),
  ];
  const card = document.querySelector(selector);
  return card ? tree(card) : null;
}
"""
CONTAINER_BOX = """
(selector) => {
  const container = document.querySelector(selector).closest('.fr-container');
  if (!container) return { x: null, width: null };
  const box = container.getBoundingClientRect();
  return { x: box.x, width: box.width };
}
"""
TITLE_AGAINST_FAVORITE = """
() => {
  const card = document.querySelector('.csplab-offer-card');
  const link = card.querySelector('.fr-card__title a');
  const favorite = card.querySelector('.csplab-offer-card__favorite').getBoundingClientRect();
  const lines = [...link.getClientRects()];
  return {
    lines: lines.length,
    overlaps: lines.some((line) => line.left < favorite.right && line.right > favorite.left
      && line.top < favorite.bottom && line.bottom > favorite.top),
  };
}
"""


def _node(raw: list[Any]) -> Node:
    tag, classes, children = raw
    return tag, tuple(classes), [_node(child) for child in children]


def open_list(
    page: Page, live_server, name: str, viewport: ViewportSize, **params: str
) -> None:
    page.set_viewport_size(viewport)
    query = f"?{urllib.parse.urlencode(params)}" if params else ""
    url = f"{live_server.url}{reverse(VERSIONS[name])}{query}"
    if name == "mixte":
        with page.expect_response("**/donnees.json"):
            page.goto(url)
        page.wait_for_timeout(500)
    else:
        page.goto(url)


def log_in(page: Page, live_server) -> None:
    page.goto(f"{live_server.url}{LOGIN_PATH}")


@pytest.mark.e2e
@pytest.mark.parametrize("name", VERSIONS)
def test_the_first_card_has_the_same_structure_in_the_browser(
    page: Page, live_server, db, name
):
    open_list(page, live_server, name, DESKTOP)

    raw = page.evaluate(FIRST_CARD_TREE, CARD)

    assert raw is not None
    assert normalize(_node(raw)) == EXPECTED_SIGNATURE


@pytest.mark.e2e
@pytest.mark.parametrize("viewport", [DESKTOP, MOBILE], ids=["1280", "400"])
def test_the_list_container_has_the_same_place_and_width_on_the_three_pages(
    page: Page, live_server, db, viewport
):
    boxes = {}
    for name in VERSIONS:
        open_list(page, live_server, name, viewport)
        boxes[name] = page.evaluate(CONTAINER_BOX, CARD)

    for name, box in boxes.items():
        assert box["x"] is not None, f"{name} : la liste est hors d'un .fr-container"
    reference = boxes["originale"]
    for name, box in boxes.items():
        assert abs(box["x"] - reference["x"]) <= TOLERANCE_PX, (name, boxes)
        assert abs(box["width"] - reference["width"]) <= TOLERANCE_PX, (name, boxes)
    assert reference["x"] > 0 or viewport["width"] == MOBILE["width"]
    assert reference["width"] > 0


@pytest.mark.e2e
@pytest.mark.parametrize("name", VERSIONS)
def test_the_list_header_shows_the_alert_bell_and_the_rss_button(
    page: Page, live_server, db, name
):
    open_list(page, live_server, name, DESKTOP)

    expect(page.get_by_role("link", name="Créer une alerte")).to_be_visible()
    expect(page.get_by_role("button", name="Flux RSS")).to_be_visible()


@pytest.mark.e2e
@pytest.mark.parametrize("name", VERSIONS)
def test_the_cards_make_two_columns_on_a_wide_screen_and_one_on_mobile(
    page: Page, live_server, db, name
):
    open_list(page, live_server, name, DESKTOP)
    first, second = (page.locator(CARD).nth(index).bounding_box() for index in (0, 1))
    assert first and second
    assert abs(first["y"] - second["y"]) <= TOLERANCE_PX
    assert second["x"] > first["x"] + first["width"] / 2

    open_list(page, live_server, name, MOBILE)
    first, second = (page.locator(CARD).nth(index).bounding_box() for index in (0, 1))
    assert first and second
    assert abs(first["x"] - second["x"]) <= TOLERANCE_PX
    assert second["y"] > first["y"] + first["height"] / 2


@pytest.mark.e2e
@pytest.mark.parametrize("name", VERSIONS)
def test_clicking_the_card_outside_the_favorite_opens_the_offer(
    page: Page, live_server, db, name
):
    open_list(page, live_server, name, DESKTOP)
    page.locator(CARD).first.scroll_into_view_if_needed()
    box = page.locator(CARD).first.bounding_box()
    assert box

    page.mouse.click(box["x"] + 24, box["y"] + box["height"] - 24)

    expect(page.get_by_role("heading", name="Missions").first).to_be_visible()


@pytest.mark.e2e
@pytest.mark.parametrize("name", VERSIONS)
def test_the_favorite_in_the_card_does_not_open_the_offer(
    page: Page, live_server, db, name
):
    log_in(page, live_server)
    open_list(page, live_server, name, DESKTOP)
    list_url = page.url

    page.locator(CARD).first.get_by_role(
        "button", name=re.compile("Ajouter aux favoris")
    ).click()

    expect(
        page.locator(CARD).first.get_by_role(
            "button", name=re.compile("Retirer des favoris")
        )
    ).to_be_visible()
    assert page.url == list_url


@pytest.mark.e2e
@pytest.mark.parametrize("name", VERSIONS)
def test_a_long_title_does_not_run_under_the_favorite_on_mobile(
    page: Page, live_server, db, name
):
    open_list(page, live_server, name, MOBILE, q="geriatrie")

    measure = page.evaluate(TITLE_AGAINST_FAVORITE)

    assert measure["lines"] >= MIN_TITLE_LINES, (
        "le titre doit être assez long pour passer à la ligne"
    )
    assert measure["overlaps"] is False


@pytest.mark.e2e
@pytest.mark.parametrize("name", VERSIONS)
def test_after_a_filter_the_first_card_keeps_the_same_structure(
    page: Page, live_server, db, name
):
    open_list(page, live_server, name, DESKTOP)

    page.locator("label[for=offers-teletravail]").click()
    if name == "originale":
        page.locator("form[role=search] button[type=submit]").click()
    expect(page.locator("h2[data-offers-count]")).to_contain_text("117 offres")

    raw = page.evaluate(FIRST_CARD_TREE, CARD)

    assert raw is not None
    assert normalize(_node(raw)) == EXPECTED_SIGNATURE


@pytest.mark.e2e
@pytest.mark.parametrize("name", VERSIONS)
def test_the_icon_only_favorite_is_at_least_44_pixels_with_a_readable_name(
    page: Page, live_server, db, name
):
    log_in(page, live_server)
    open_list(page, live_server, name, DESKTOP)
    card = page.locator(CARD).first
    button = card.get_by_role("button", name=re.compile("^Ajouter aux favoris"))

    box = button.bounding_box()
    assert box
    assert box["width"] >= MIN_TOUCH_PX
    assert box["height"] >= MIN_TOUCH_PX
    assert box["width"] < MAX_ICON_BUTTON_PX, "le libellé ne doit pas s'afficher"
    expect(button).to_have_accessible_name(re.compile("^Ajouter aux favoris"))
    expect(button).to_have_attribute("aria-pressed", "false")

    button.click()

    pressed = card.get_by_role("button", name=re.compile("^Retirer des favoris"))
    expect(pressed).to_have_accessible_name(re.compile("^Retirer des favoris"))
    expect(pressed).to_have_attribute("aria-pressed", "true")
    after = pressed.bounding_box()
    assert after
    assert after["width"] >= MIN_TOUCH_PX
    assert after["height"] >= MIN_TOUCH_PX
