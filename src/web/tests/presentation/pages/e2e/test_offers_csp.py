import re

import pytest
from playwright.sync_api import BrowserContext, ConsoleMessage, Page, expect

from tests.presentation.pages.e2e.offers_page import field, results_heading


@pytest.mark.e2e
class TestOffersContentSecurityPolicy:
    def test_every_gesture_runs_without_csp_violation(
        self, context: BrowserContext, page: Page, offers_url: str
    ) -> None:
        violations: list[str] = []

        def collect(message: ConsoleMessage) -> None:
            if "Content Security Policy" in message.text:
                violations.append(message.text)

        page.on("console", collect)
        context.grant_permissions(["geolocation"])
        context.set_geolocation({"latitude": 48.8566, "longitude": 2.3522})

        page.goto(offers_url)
        field(page, "Domaine").select_option("Administration et gestion")
        expect(page).to_have_url(re.compile(r"[?&]domaine="))
        page.get_by_role("link", name="Page suivante").first.click()
        page.get_by_role("button", name="Géolocalisez-moi").filter(visible=True).click()
        field(page, "Distance maximale en kilomètres").select_option("100")
        expect(page).to_have_url(re.compile(r"[?&]distance=100"))

        combobox = page.get_by_role("combobox", name="Rechercher un employeur").filter(
            visible=True
        )
        combobox.fill("Ville de")
        expect(page.get_by_role("listbox")).to_be_visible()
        page.keyboard.press("Escape")

        page.get_by_role("button", name="Parcourir les structures").filter(
            visible=True
        ).click()
        expect(page.get_by_role("tree")).to_be_visible()

        page.goto(offers_url)
        page.get_by_role("button", name=re.compile("favori", re.I)).first.click()
        page.locator("main").get_by_role("link").filter(has_text="(H/F)").first.click()
        expect(page.get_by_role("dialog")).to_be_visible()
        page.keyboard.press("Escape")
        expect(results_heading(page)).to_be_visible()

        assert violations == []
