import re

import pytest
from playwright.sync_api import BrowserContext, Geolocation, Page, expect

from tests.presentation.pages.e2e.offers_page import (
    count_offers,
    count_text,
    field,
    results_heading,
)

BORDEAUX: Geolocation = {"latitude": 44.8378, "longitude": -0.5792}
DISTANCES = ["5", "10", "20", "30", "40", "50", "100"]


@pytest.mark.e2e
class TestOffersByLocation:
    def test_geolocation_and_maximum_distance_narrow_the_offers(
        self, context: BrowserContext, page: Page, offers_url: str
    ) -> None:
        context.grant_permissions(["geolocation"])
        context.set_geolocation(BORDEAUX)
        page.goto(offers_url)
        distance = field(page, "Distance maximale en kilomètres")
        assert [
            value
            for value in distance.locator("option").evaluate_all(
                "options => options.map(option => option.value)"
            )
            if value
        ] == DISTANCES

        page.get_by_role("button", name="Géolocalisez-moi").filter(visible=True).click()
        distance.select_option("50")

        expect(results_heading(page)).to_contain_text(
            count_text(count_offers(place="Gironde (33)"))
        )
        expect(page).to_have_url(re.compile(r"[?&]distance=50"))


@pytest.mark.e2e
class TestOffersByEmployer:
    def test_employer_suggestions_are_usable_with_the_keyboard(
        self, page: Page, offers_url: str
    ) -> None:
        employer = "Préfecture de la Gironde"
        page.goto(offers_url)
        combobox = page.get_by_role("combobox", name="Rechercher un employeur").filter(
            visible=True
        )
        combobox.focus()

        page.keyboard.type("Préfecture de la Gir")
        listbox = page.get_by_role("listbox")
        expect(listbox.get_by_role("option", name=employer)).to_be_visible()
        expect(combobox).to_have_attribute("aria-expanded", "true")

        page.keyboard.press("ArrowDown")
        expect(listbox.get_by_role("option", name=employer)).to_have_attribute(
            "aria-selected", "true"
        )
        page.keyboard.press("Enter")

        expect(combobox).to_have_value(employer)
        expect(combobox).to_have_attribute("aria-expanded", "false")
        expect(results_heading(page)).to_contain_text(
            count_text(count_offers(employer=employer))
        )
        expect(page).to_have_url(re.compile(r"[?&]employeur="))

    def test_structures_tree_is_browsable_with_the_keyboard(
        self, page: Page, offers_url: str
    ) -> None:
        employer = "Direction interministérielle du numérique"
        page.goto(offers_url)

        page.get_by_role("button", name="Parcourir les structures").filter(
            visible=True
        ).click()
        tree = page.get_by_role("tree")
        expect(tree).to_be_visible()
        versant = tree.get_by_role(
            "treeitem", name="Fonction publique de l'État", exact=True
        )
        versant.focus()

        page.keyboard.press("ArrowRight")
        expect(versant).to_have_attribute("aria-expanded", "true")
        kind = tree.get_by_role(
            "treeitem", name="Administrations centrales", exact=True
        )
        expect(kind).to_be_visible()
        page.keyboard.press("ArrowDown")
        expect(kind).to_be_focused()
        page.keyboard.press("ArrowRight")
        expect(kind).to_have_attribute("aria-expanded", "true")
        target = tree.get_by_role("treeitem", name=employer, exact=True)
        expect(target).to_be_visible()
        for _ in range(3):
            page.keyboard.press("ArrowDown")
        expect(target).to_be_focused()
        page.keyboard.press("Enter")

        expect(results_heading(page)).to_contain_text(
            count_text(count_offers(employer=employer))
        )
        expect(page).to_have_url(re.compile(r"[?&]employeur="))
