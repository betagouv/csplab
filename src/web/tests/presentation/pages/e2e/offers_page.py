"""What a user sees on the offers search page, shared by the e2e tests."""

import re

from playwright.sync_api import Locator, Page

from presentation.pages.stub_offers import OFFERS

COUNT_HEADING = re.compile(r"^\s*\d+ offres? d'emploi")


def field(page: Page, label: str) -> Locator:
    return page.get_by_label(label, exact=True).filter(visible=True)


def results_heading(page: Page) -> Locator:
    return page.get_by_role("heading", name=COUNT_HEADING)


def count_text(count: int) -> str:
    return f"{count} offre{'s' if count > 1 else ''} d'emploi"


def count_offers(**criteria: str) -> int:
    return sum(
        all(offer[key] == value for key, value in criteria.items()) for offer in OFFERS
    )


def mark_document(page: Page) -> None:
    page.evaluate("window.__offersDocument = true")


def is_same_document(page: Page) -> bool:
    return page.evaluate("window.__offersDocument === true")
