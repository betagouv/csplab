import pytest
from playwright.sync_api import Page, expect

from infrastructure.factories.editorial.news_django_factory import NewsDjangoFactory
from tests.utils.axe import assert_no_axe_violations

IMAGES = "**/actualites/images/**"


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

    @pytest.mark.parametrize(
        ("path", "images"),
        [("", 2), ("/mois-de-l-innovation-publique-en-normandie", 2)],
    )
    def test_images_have_no_violations(
        self,
        page: Page,
        live_server,
        example_news,
        editorial_images_configured,
        example_image,
        path,
        images,
    ) -> None:
        page.route(
            IMAGES,
            lambda route: route.fulfill(content_type="image/jpeg", body=example_image),
        )
        page.goto(f"{live_server.url}/actualites{path}")

        expect(page.locator("[data-news-image] img")).to_have_count(images)
        assert_no_axe_violations(page)

    def test_removed_images_have_no_violations(
        self, page: Page, live_server, example_news, editorial_images_configured
    ) -> None:
        page.route(IMAGES, lambda route: route.fulfill(status=404))
        page.goto(
            f"{live_server.url}/actualites/mois-de-l-innovation-publique-en-normandie"
        )

        expect(page.locator("[data-news-image]")).to_have_count(0)
        assert_no_axe_violations(page)
