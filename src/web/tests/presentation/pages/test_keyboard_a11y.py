import pytest
from django.urls import reverse
from playwright.sync_api import Page, ViewportSize

DESKTOP: ViewportSize = {"width": 1280, "height": 900}
MOBILE: ViewportSize = {"width": 400, "height": 800}
ACTIVE_LABEL = """() => {
    const el = document.activeElement;
    return (el.textContent || el.getAttribute('aria-label') || el.tagName).trim();
}"""
ACTIVE_INSIDE = "selector => !!document.activeElement.closest(selector)"


def open_home(page: Page, live_server, viewport: ViewportSize) -> None:
    page.set_viewport_size(viewport)
    page.goto(f"{live_server.url}{reverse('pages:home')}")
    page.wait_for_load_state("load")


@pytest.mark.accessibility
class TestKeyboardNavigation:
    def test_skip_link_is_visible_on_focus_and_leads_to_content(
        self, page: Page, live_server, db
    ) -> None:
        open_home(page, live_server, DESKTOP)
        page.keyboard.press("Tab")
        skip_link = page.locator(".fr-skiplinks a").first
        assert skip_link.evaluate("el => el === document.activeElement")
        box = skip_link.bounding_box()
        assert box is not None
        assert box["y"] >= 0
        assert box["height"] > 1
        assert skip_link.get_attribute("href") == "#content"

        page.keyboard.press("Enter")
        assert page.evaluate("location.hash") == "#content"
        page.keyboard.press("Tab")
        assert page.evaluate(ACTIVE_INSIDE, "#content")

    def test_header_tab_order_follows_visual_order(
        self, page: Page, live_server, db
    ) -> None:
        open_home(page, live_server, DESKTOP)
        order = []
        for _ in range(5):
            page.keyboard.press("Tab")
            order.append(" ".join(page.evaluate(ACTIVE_LABEL).split()))
        assert order == [
            "Contenu",
            "Pied de page",
            "Choisir le service public Lab",
            "Espace recruteurs",
            "Espace candidat",
        ]

    @pytest.mark.xfail(
        reason="Le bouton Menu est masqué à toutes les largeurs "
        "(_dsfr-patches.scss, #fr-btn-menu-mobile { display: none }) alors que le "
        "DSFR masque les liens de l'en-tête sous 992 px : sur mobile, ni le menu ni "
        "les liens « Espace recruteurs » / « Espace candidat » ne sont atteignables.",
        strict=True,
    )
    def test_mobile_menu_traps_focus_and_closes_with_escape(
        self, page: Page, live_server, db
    ) -> None:
        open_home(page, live_server, MOBILE)
        button = page.locator("#fr-btn-menu-mobile")
        button.click(timeout=2000)
        menu = page.locator("#fr-menu-mobile")
        assert "fr-modal--opened" in (menu.get_attribute("class") or "")

        for _ in range(8):
            page.keyboard.press("Tab")
            assert page.evaluate(ACTIVE_INSIDE, "#fr-menu-mobile")

        page.keyboard.press("Escape")
        assert "fr-modal--opened" not in (menu.get_attribute("class") or "")
        assert button.evaluate("el => el === document.activeElement")

    def test_candidate_drawer_traps_focus_and_closes_with_escape(
        self, page: Page, live_server, db
    ) -> None:
        page.goto(f"{live_server.url}{reverse('candidate:franceconnect')}")
        page.goto(f"{live_server.url}{reverse('candidate:alerts')}")
        page.evaluate(
            """url => {
                const link = document.createElement('a');
                link.id = 'drawer-trigger';
                link.href = url;
                link.textContent = 'Créer une alerte';
                link.setAttribute('data-drawer-open', '');
                link.setAttribute('hx-get', url);
                link.setAttribute('hx-target', 'body');
                link.setAttribute('hx-swap', 'beforeend');
                document.querySelector('main').prepend(link);
                htmx.process(link);
            }""",
            reverse("candidate:alert_edit"),
        )
        page.locator("#drawer-trigger").focus()
        page.keyboard.press("Enter")
        drawer = page.locator("dialog[data-drawer][open]")
        drawer.wait_for(state="visible")

        for _ in range(10):
            page.keyboard.press("Tab")
            assert page.evaluate(
                "() => document.activeElement === document.body || "
                "!!document.activeElement.closest('dialog[data-drawer]')"
            )

        page.keyboard.press("Escape")
        assert page.locator("dialog[data-drawer][open]").count() == 0
        assert page.evaluate("document.activeElement.id") == "drawer-trigger"
