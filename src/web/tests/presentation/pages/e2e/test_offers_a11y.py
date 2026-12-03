import re

import pytest
from playwright.sync_api import Page, expect

from tests.presentation.pages.e2e.offers_page import field
from tests.utils.axe import assert_no_axe_violations


@pytest.mark.accessibility
class TestOffersAccessibility:
    def test_page_has_no_violations(self, page: Page, offers_url: str) -> None:
        page.goto(offers_url)
        assert_no_axe_violations(page)

    def test_page_on_phone_has_no_violations(self, page: Page, offers_url: str) -> None:
        page.set_viewport_size({"width": 390, "height": 844})
        page.goto(offers_url)
        assert_no_axe_violations(page)

    def test_open_drawer_has_no_violations(self, page: Page, offers_url: str) -> None:
        page.goto(offers_url)
        page.locator("main").get_by_role("link").filter(has_text="(H/F)").first.click()
        expect(page.get_by_role("dialog")).to_be_visible()
        assert_no_axe_violations(page)

    def test_open_suggestions_have_no_violations(
        self, page: Page, offers_url: str
    ) -> None:
        page.goto(offers_url)
        page.get_by_role("combobox", name="Rechercher un employeur").filter(
            visible=True
        ).fill("Ville de")
        expect(page.get_by_role("listbox")).to_be_visible()
        assert_no_axe_violations(page)

    def test_open_tree_has_no_violations(self, page: Page, offers_url: str) -> None:
        page.goto(offers_url)
        page.get_by_role("button", name="Parcourir les structures").filter(
            visible=True
        ).click()
        tree = page.get_by_role("tree")
        tree.get_by_role(
            "treeitem", name="Fonction publique Territoriale", exact=True
        ).click()
        tree.get_by_role("treeitem", name="Régions", exact=True).click()
        expect(tree.get_by_role("treeitem", name="Région Bretagne")).to_be_visible()
        assert_no_axe_violations(page)

    def test_filtered_page_has_no_violations(self, page: Page, offers_url: str) -> None:
        page.goto(offers_url)
        field(page, "Domaine").select_option("Éducation et formation")
        expect(page).to_have_url(re.compile(r"[?&]domaine="))
        assert_no_axe_violations(page)
