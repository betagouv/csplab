import re

import pytest
from playwright.sync_api import Page, expect

from presentation.pages.stub_offers import OFFERS
from tests.presentation.pages.e2e.offers_page import (
    count_offers,
    count_text,
    field,
    is_same_document,
    mark_document,
    results_heading,
)

DOMAIN = "Numérique et systèmes d'information"
REGION = "Île-de-France"


@pytest.mark.e2e
class TestOffersFilters:
    def test_filter_applies_on_change_without_reloading_the_page(
        self, page: Page, offers_url: str
    ) -> None:
        page.goto(offers_url)
        expect(results_heading(page)).to_contain_text(count_text(len(OFFERS)))
        mark_document(page)

        field(page, "Domaine").select_option(DOMAIN)

        expect(results_heading(page)).to_contain_text(
            count_text(count_offers(domain=DOMAIN))
        )
        expect(page).to_have_url(re.compile(r"[?&]domaine=Num"))
        assert is_same_document(page)

    def test_shared_link_reloads_in_the_same_state(
        self, page: Page, offers_url: str
    ) -> None:
        page.goto(offers_url)
        field(page, "Domaine").select_option(DOMAIN)
        expect(page).to_have_url(re.compile(r"[?&]domaine=Num"))

        page.reload()

        expect(field(page, "Domaine")).to_have_value(DOMAIN)
        expect(results_heading(page)).to_contain_text(
            count_text(count_offers(domain=DOMAIN))
        )

    def test_browser_back_returns_to_the_previous_search(
        self, page: Page, offers_url: str
    ) -> None:
        page.goto(offers_url)
        field(page, "Domaine").select_option(DOMAIN)
        expect(page).to_have_url(re.compile(r"[?&]domaine=Num"))
        field(page, "Région").select_option(REGION)
        expect(results_heading(page)).to_contain_text(
            count_text(count_offers(domain=DOMAIN, region=REGION))
        )

        page.go_back()

        expect(page).not_to_have_url(re.compile(r"region=[^&]"))
        expect(page).to_have_url(re.compile(r"[?&]domaine=Num"))
        expect(results_heading(page)).to_contain_text(
            count_text(count_offers(domain=DOMAIN))
        )
        expect(field(page, "Domaine")).to_have_value(DOMAIN)
        expect(field(page, "Région")).to_have_value("")


@pytest.mark.e2e
class TestOffersPagination:
    def test_next_page_link_shows_the_second_page(
        self, page: Page, offers_url: str
    ) -> None:
        page.goto(offers_url)
        mark_document(page)

        page.get_by_role("link", name="Page suivante").first.click()

        expect(page).to_have_url(re.compile(r"[?&]page=2"))
        expect(page.get_by_role("link", name="2", exact=True)).to_have_attribute(
            "aria-current", "page"
        )
        assert is_same_document(page)


@pytest.mark.e2e
class TestOffersCountAnnouncement:
    def test_result_count_is_announced_after_a_filter(
        self, page: Page, offers_url: str
    ) -> None:
        page.goto(offers_url)

        field(page, "Domaine").select_option(DOMAIN)

        expect(
            page.get_by_role("status").filter(has_text=re.compile(r"\d+ offre"))
        ).to_contain_text(count_text(count_offers(domain=DOMAIN)))
