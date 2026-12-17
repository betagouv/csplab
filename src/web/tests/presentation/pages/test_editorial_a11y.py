from http import HTTPStatus
from io import BytesIO
from typing import Any, cast

import pytest
from django.conf import settings
from django.core.files.base import ContentFile
from django.urls import reverse
from PIL import Image as PilImage
from playwright.sync_api import Page
from wagtail.images.models import Image
from wagtail.models import Collection, Locale, Site
from wagtail.models import Page as WagtailPage

from presentation.editorial import seed_data
from presentation.editorial.models import (
    AdviceIndexPage,
    AdvicePage,
    FreePage,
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
    "page libre de démonstration": lambda: f"/{seed_data.FREE_PAGE_SLUG}/",
}


def demo_free_page_body() -> list:
    if Collection.get_first_root_node() is None:
        Collection.add_root(name="Racine")
    buffer = BytesIO()
    PilImage.new("RGB", (800, 450), (0, 0, 145)).save(buffer, "PNG")
    image = Image.objects.create(
        title="Image de démonstration",
        file=ContentFile(buffer.getvalue(), name="demo.png"),
        width=800,
        height=450,
    )
    return [
        (
            kind,
            {**cast("dict[str, Any]", value), "image": image}
            if kind == "image"
            else value,
        )
        for kind, value in seed_data.FREE_PAGE_BODY
    ]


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
    home.add_child(
        instance=FreePage(
            title=seed_data.FREE_PAGE_TITLE,
            slug=seed_data.FREE_PAGE_SLUG,
            body=demo_free_page_body(),
        )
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
        assert response is not None
        assert response.status == HTTPStatus.OK
        assert_no_axe_violations(page)
