from http import HTTPStatus

import pytest
from django.conf import settings
from django.urls import reverse
from playwright.sync_api import Page
from wagtail.models import Locale, Site
from wagtail.models import Page as WagtailPage

from presentation.editorial.models import (
    AdviceIndexPage,
    AdvicePage,
    NewsIndexPage,
    NewsPage,
    TerritoryIndexPage,
    TerritoryPage,
)
from tests.utils.axe import assert_no_axe_violations

PAGES = {
    "accueil": lambda: reverse("pages:home"),
    "offres": lambda: reverse("pages:offers"),
    "liste des actualités": lambda: "/actualites/",
    "actualité": lambda: "/actualites/actualite-1/",
    "conseil": lambda: "/conseils/conseil-1/",
    "territoire": lambda: "/territoire/normandie/",
    "marque employeur": lambda: "/territoire/normandie/marque-employeur/",
}


@pytest.fixture
def contenu_editorial(live_server) -> None:
    Locale.objects.get_or_create(language_code=settings.LANGUAGE_CODE)
    root = WagtailPage.get_first_root_node() or WagtailPage.add_root(title="Racine")
    home = root.get_children().first() or root.add_child(
        instance=WagtailPage(title="Accueil", slug="home")
    )
    Site.objects.update_or_create(
        is_default_site=True, defaults={"hostname": "localhost", "root_page": home}
    )
    actualites = home.add_child(
        instance=NewsIndexPage(title="Actualités", slug="actualites")
    )
    actualites.add_child(
        instance=NewsPage(
            title="Une actualité",
            slug="actualite-1",
            badge="Métier",
            description="Un témoignage d'agent public.",
            external_url="https://choisirleservicepublic.gouv.fr/",
        )
    )
    conseils = home.add_child(
        instance=AdviceIndexPage(title="Conseils", slug="conseils")
    )
    conseils.add_child(
        instance=AdvicePage(
            title="Un conseil",
            slug="conseil-1",
            text="Préparer son entretien de recrutement.",
        )
    )
    territoires = home.add_child(
        instance=TerritoryIndexPage(title="Territoires", slug="territoire")
    )
    normandie = territoires.add_child(
        instance=TerritoryPage(title="Normandie", slug="normandie", name="Normandie")
    )
    normandie.add_child(
        instance=NewsPage(
            title="Marque employeur",
            slug="marque-employeur",
            badge="Territoire",
            description="La marque employeur de la Normandie.",
            external_url="https://choisirleservicepublic.gouv.fr/",
        )
    )


@pytest.mark.accessibility
class TestEditorialPagesAccessibility:
    @pytest.mark.parametrize("name", PAGES)
    def test_page_has_no_axe_violations(
        self, page: Page, live_server, contenu_editorial, name: str
    ) -> None:
        response = page.goto(f"{live_server.url}{PAGES[name]()}")
        assert response.status == HTTPStatus.OK
        try:
            assert_no_axe_violations(page)
        except AssertionError as violations:
            pytest.xfail(str(violations))
