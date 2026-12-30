import pytest
from playwright.sync_api import Page, expect

from infrastructure.factories.editorial.news_django_factory import NewsDjangoFactory
from tests.utils.axe import assert_no_axe_violations


@pytest.mark.accessibility
class TestNewsAccessibility:
    def test_list_has_no_violations(
        self, page: Page, live_server, example_news
    ) -> None:
        page.goto(f"{live_server.url}/actualites")

        expect(page.locator(".fr-card")).to_have_count(3)
        assert_no_axe_violations(page)

    def test_paginated_list_has_no_violations(
        self, page: Page, live_server, example_news
    ) -> None:
        NewsDjangoFactory.create_batch(10)

        for number, cards in ((1, 12), (2, 1)):
            page.goto(f"{live_server.url}/actualites?page={number}")

            expect(page.locator(".fr-card")).to_have_count(cards)
            assert_no_axe_violations(page)

    def test_empty_list_has_no_violations(self, page: Page, live_server) -> None:
        page.goto(f"{live_server.url}/actualites")

        expect(page.get_by_text("Aucune actualité pour le moment.")).to_be_visible()
        assert_no_axe_violations(page)

    @pytest.mark.parametrize(
        "slug",
        [
            "mois-de-l-innovation-publique-en-normandie",
            "ouverture-des-inscriptions",
            "decouvrir-les-metiers-du-numerique",
        ],
    )
    def test_detail_has_no_violations(
        self, page: Page, live_server, example_news, slug
    ) -> None:
        page.goto(f"{live_server.url}/actualites/{slug}")

        expect(page.locator("article h1")).to_be_visible()
        assert_no_axe_violations(page)
