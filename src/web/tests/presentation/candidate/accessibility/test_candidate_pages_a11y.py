from http import HTTPStatus

import pytest
from django.urls import reverse
from playwright.sync_api import Page

from tests.utils.axe import assert_no_axe_violations

PUBLIC: dict[str, tuple[str, list[str]]] = {
    "connexion": ("candidate:login", []),
    "conseils": ("candidate:advice", []),
}
CONNECTED = {
    "accueil candidat": ("candidate:home", []),
    "suivi des candidatures": ("candidate:applications", []),
    "détail d'une candidature": ("candidate:application_detail", [1]),
    "alertes emploi": ("candidate:alerts", []),
}


def check(page: Page, live_server, name: str) -> None:
    assert_no_axe_violations(page)


@pytest.mark.accessibility
class TestCandidatePagesAccessibility:
    @pytest.mark.parametrize("name", PUBLIC)
    def test_public_page_has_no_axe_violations(
        self, page: Page, live_server, db, name: str
    ) -> None:
        route, args = PUBLIC[name]
        response = page.goto(f"{live_server.url}{reverse(route, args=args)}")
        assert response is not None
        assert response.status == HTTPStatus.OK
        assert reverse(route, args=args) in page.url
        check(page, live_server, name)

    @pytest.mark.parametrize("name", CONNECTED)
    def test_connected_page_has_no_axe_violations(
        self, page: Page, live_server, db, name: str
    ) -> None:
        page.goto(f"{live_server.url}{reverse('candidate:franceconnect')}")
        route, args = CONNECTED[name]
        response = page.goto(f"{live_server.url}{reverse(route, args=args)}")
        assert response is not None
        assert response.status == HTTPStatus.OK
        assert reverse(route, args=args) in page.url
        check(page, live_server, name)
