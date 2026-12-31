import pytest
from playwright.sync_api import Page, Route, expect

from infrastructure.factories.editorial.news_django_factory import NewsDjangoFactory
from tests.utils.editorial_images import image

MAIN, BODY = f"{'a' * 64}.jpg", f"{'b' * 64}.jpg"
SIZE = {"width": 800, "height": 600}
IMAGES = "**/actualites/images/**"


@pytest.fixture(autouse=True)
def illustrated_news(db, editorial_images_configured) -> None:
    NewsDjangoFactory(
        slug="salon",
        content={
            "image": {**image(MAIN), **SIZE},
            "body": [
                {"type": "image", "image": {**image(BODY), **SIZE}},
                {"type": "heading", "text": "La suite"},
            ],
        },
    )


@pytest.mark.e2e
class TestNewsImages:
    @pytest.mark.parametrize("path", ["/actualites", "/actualites/salon"])
    def test_broken_image_leaves_no_block(self, page: Page, live_server, path) -> None:
        page.route(IMAGES, lambda route: route.fulfill(status=404))

        page.goto(f"{live_server.url}{path}")

        expect(page.get_by_text("Titre de salon").first).to_be_visible()
        expect(page.locator("[data-news-image]")).to_have_count(0)

    def test_images_keep_their_shape_and_do_not_move_the_page(
        self, page: Page, live_server, example_image
    ) -> None:
        waiting: list[Route] = []
        page.route(IMAGES, lambda route: waiting.append(route))
        page.set_viewport_size({"width": 375, "height": 812})
        page.goto(f"{live_server.url}/actualites/salon", wait_until="domcontentloaded")
        page.evaluate("document.fonts.ready")
        images, following = page.locator("[data-news-image] img"), page.locator("h2")
        following.first.scroll_into_view_if_needed()
        expect(images).to_have_count(2)
        page.wait_for_function("document.querySelectorAll('article img').length === 2")
        page.wait_for_timeout(300)
        before = following.first.evaluate("e => e.offsetTop")

        for route in waiting:
            route.fulfill(content_type="image/jpeg", body=example_image)
        page.wait_for_function(
            "[...document.querySelectorAll('article img')].every(i => i.naturalWidth)"
        )

        assert len(waiting) == images.count()
        assert following.first.evaluate("e => e.offsetTop") == before
        ratios = images.evaluate_all("l => l.map(i => i.clientWidth / i.clientHeight)")
        assert ratios == pytest.approx([4 / 3, 4 / 3], rel=0.01)
