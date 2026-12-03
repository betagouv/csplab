import re

import pytest
from playwright.sync_api import Page, expect

from presentation.pages.stub_offers import OFFERS
from tests.presentation.pages.e2e.offers_page import field

NEWEST_OFFER = max(OFFERS, key=lambda offer: offer["since"])


@pytest.mark.e2e
class TestOfferDrawerKeyboard:
    def test_drawer_opens_and_closes_with_keyboard_and_focus_returns(
        self, page: Page, offers_url: str
    ) -> None:
        page.goto(offers_url)
        trigger = page.get_by_role("link", name=NEWEST_OFFER["title"]).first
        trigger.focus()

        page.keyboard.press("Enter")

        drawer = page.get_by_role("dialog")
        expect(drawer).to_be_visible()
        expect(drawer).to_contain_text(NEWEST_OFFER["employer"])
        expect(drawer.get_by_role("button", name="Fermer")).to_be_focused()

        page.keyboard.press("Escape")

        expect(drawer).to_be_hidden()
        expect(trigger).to_be_focused()


@pytest.mark.e2e
class TestOfferFavorite:
    def test_favorite_button_toggles_pressed_state(
        self, page: Page, offers_url: str
    ) -> None:
        page.goto(offers_url)
        favorite = page.get_by_role("button", name=re.compile("favori", re.I)).first
        expect(favorite).to_have_attribute("aria-pressed", "false")

        favorite.click()
        expect(favorite).to_have_attribute("aria-pressed", "true")

        favorite.click()
        expect(favorite).to_have_attribute("aria-pressed", "false")


@pytest.mark.e2e
class TestOffersFiltersOnPhone:
    def test_filters_are_in_a_collapsible_element(
        self, page: Page, offers_url: str
    ) -> None:
        page.set_viewport_size({"width": 390, "height": 844})
        page.goto(offers_url)
        toggle = page.get_by_role("button", name=re.compile("filtres", re.I))
        expect(toggle).to_have_attribute("aria-expanded", "false")
        expect(field(page, "Domaine")).to_have_count(0)

        toggle.click()

        expect(toggle).to_have_attribute("aria-expanded", "true")
        expect(field(page, "Domaine")).to_be_visible()
