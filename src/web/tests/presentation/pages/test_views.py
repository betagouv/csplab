import re
from collections import Counter
from http import HTTPStatus

import pytest
import time_machine
from django.conf import settings
from django.test import Client
from django.urls import reverse
from dsfr.models import DsfrConfig

from presentation.api.changelog_api import published_fragments, title_html
from presentation.pages.views import _render_guide

API_DOCUMENTATION_PAGES = ["pages:api_guide", "api:redoc", "pages:api_changelog"]


@pytest.mark.parametrize("url_name", API_DOCUMENTATION_PAGES)
def test_api_documentation_pages_share_the_navigation(db, client: Client, url_name):
    response = client.get(reverse(url_name))

    nav = re.search(
        r'<nav class="fr-mb-6w" aria-label="Documentation de l\'API">.*?</nav>',
        response.content.decode(),
        re.S,
    )
    assert nav
    for page in API_DOCUMENTATION_PAGES:
        assert (f'href="{reverse(page)}"' in nav[0]) == (page != url_name)
    assert response.context["tchap_url"] in nav[0]
    assert response.context["ticket_form_url"] in nav[0]


class TestApiGuideView:
    def test_page_loads_successfully(self, db, client: Client):
        response = client.get(reverse("pages:api_guide"))

        assert response.status_code == HTTPStatus.OK
        assert "pages/api_guide.html" in [t.name for t in response.templates]

    def test_renders_guide_with_side_menu(self, db, client: Client):
        response = client.get(reverse("pages:api_guide"))

        assert response.context["toc_items"]
        assert 'class="fr-h1"' in response.content.decode()


class TestApiChangelogView:
    def test_lists_every_change_with_an_anchor(self, db, client: Client):
        response = client.get(reverse("pages:api_changelog"))

        assert response.status_code == HTTPStatus.OK
        content = response.content.decode()
        assert content.count("<article id=") == response.context["total"]
        assert 'href="/api/changelog.md"' in content
        assert 'type="application/atom+xml"' in content
        assert (
            '<a href="https://github.com/betagouv/csplab/pull/2084" target="_blank" '
            'rel="noopener" title="PR #2084 - nouvelle fenêtre">'
        ) in content
        assert 'title="Markdown - nouvelle fenêtre"' in content
        day_ids = re.findall(r'<h2 id="(date-[^"]+)"', content)
        assert day_ids
        assert len(day_ids) == len(set(day_ids))

    def test_titles_each_change_under_its_day(self, db, client: Client):
        response = client.get(reverse("pages:api_changelog"))

        content = response.content.decode()
        fragment = published_fragments()[0]
        assert f'aria-labelledby="titre-{fragment.slug}"' in content
        assert (
            f'<h3 id="titre-{fragment.slug}" class="fr-h6 fr-mb-1w">'
            f"{title_html(fragment)}</h3>"
        ) in content

    def test_summarizes_the_days_with_several_changes(self, db, client: Client):
        days = Counter(fragment.date for fragment in published_fragments())
        busy_day = next(day for day, count in days.items() if count > 1)
        quiet_days = sum(1 for count in days.values() if count == 1)

        response = client.get(reverse("pages:api_changelog"))

        content = response.content.decode()
        assert content.count(">En bref</p>") == len(days) - quiet_days
        for fragment in published_fragments():
            if fragment.date == busy_day:
                assert (
                    f'<a href="#{fragment.slug}">{title_html(fragment)}</a>'
                ) in content

    def test_permalink_points_to_the_unfiltered_page(self, db, client: Client):
        response = client.get(reverse("pages:api_changelog"), {"type": "retire"})

        content = response.content.decode()
        match = re.search(r'<article id="([^"]+)"', content)
        assert match
        assert f'href="{reverse("pages:api_changelog")}#{match[1]}"' in content

    def test_filters_and_keeps_them_in_download_links(self, db, client: Client):
        response = client.get(
            reverse("pages:api_changelog"),
            {"type": "retire", "route": "POST /api/v1/offres/creer_modifier"},
        )

        content = response.content.decode()
        assert response.context["count"] < response.context["total"]
        assert content.count("<article id=") == response.context["count"]
        assert "fr-badge--warning" in content
        assert "fr-badge--new" not in content
        assert (
            'href="/api/changelog.json?type=retire'
            '&amp;route=POST+%2Fapi%2Fv1%2Foffres%2Fcreer_modifier"'
        ) in content
        checked = [t["value"] for t in response.context["types"] if t["checked"]]
        assert checked == ["retire"]

    @time_machine.travel("2027-06-30T12:00:00+02:00")
    def test_filters_upcoming_deprecations(self, db, client: Client):
        response = client.get(
            reverse("pages:api_changelog"), {"depreciation": "a_venir"}
        )

        content = response.content.decode()
        assert 0 < response.context["count"] < response.context["total"]
        assert 'id="3054-fin-oui-non-vacance-poste"' in content
        assert 'href="/api/changelog.json?depreciation=a_venir"' in content
        assert re.search(r'id="depreciation"[^>]*checked', content)

    @pytest.mark.parametrize(
        "query", [{"depuis": "hier"}, {"route": "GET /api/v1/zzz-injecte"}]
    )
    def test_ignores_an_invalid_filter_with_a_message(self, db, client: Client, query):
        response = client.get(reverse("pages:api_changelog"), query)

        assert response.status_code == HTTPStatus.OK
        assert response.context["count"] == response.context["total"]
        content = response.content.decode()
        assert "Valeur de filtre ignorée" in content
        assert "zzz-injecte" not in content

    def test_keeps_the_valid_types_of_a_partially_invalid_query(
        self, db, client: Client
    ):
        response = client.get(
            reverse("pages:api_changelog"), {"type": ["retire", "zzz-injecte"]}
        )

        content = response.content.decode()
        assert response.context["count"] < response.context["total"]
        checked = [t["value"] for t in response.context["types"] if t["checked"]]
        assert checked == ["retire"]
        assert "Valeur de filtre ignorée" in content
        assert "zzz-injecte" not in content


@pytest.mark.parametrize("url", ["/pages/guide_api", "/api/guide.md"])
def test_api_guide_links_to_tchap(db, client: Client, url):
    content = client.get(url).content.decode()

    assert settings.CSPLAB_TCHAP_URL in content
    assert "{{CSPLAB_TCHAP_URL}}" not in content


def test_llms_txt_lists_the_api_documents(db, client: Client):
    response = client.get("/llms.txt")

    assert response.status_code == HTTPStatus.OK
    content = response.content.decode()
    assert content.startswith("# CSPLab\n")
    for path in (
        "/api/guide.md",
        "/static/api/schema.yaml",
        "/api/changelog.md",
        "/api/changelog.json",
        "/api/changelog.atom",
    ):
        assert f"(http://testserver{path})" in content


class TestRenderGuide:
    def test_adds_anchor_and_dsfr_class_to_headings(self):
        html, _ = _render_guide("# L'API — POST /api/token/")

        assert '<h1 id="lapi-post-apitoken" class="fr-h1">' in html

    def test_builds_nested_side_menu_from_headings(self):
        _, toc_items = _render_guide(
            "# Guide\n\n## Authentification\n\n### Obtenir un `jeton`\n\n# Annexe"
        )

        assert toc_items == [
            {
                "label": "Authentification",
                "link": "#authentification",
                "items": [{"label": "Obtenir un jeton", "link": "#obtenir-un-jeton"}],
            },
            {"label": "Annexe", "link": "#annexe"},
        ]

    def test_keeps_document_title_out_of_side_menu(self):
        html, toc_items = _render_guide("# Guide\n\n# Annexe")

        assert toc_items == [{"label": "Annexe", "link": "#annexe"}]
        assert '<h1 id="guide" class="fr-h1">' in html

    def test_drops_markdown_table_of_contents(self):
        html, toc_items = _render_guide(
            "# Guide\n\n## Sommaire\n\n- [Offres](#offres)\n\n## Offres"
        )

        assert "Sommaire" not in html
        assert toc_items == [{"label": "Offres", "link": "#offres"}]

    def test_renders_blockquotes_as_dsfr_callouts(self):
        html, _ = _render_guide("> **Règle métier :** une règle.")

        assert '<blockquote class="fr-callout fr-my-3w">' in html

    def test_shows_route_method_as_badge_in_headings(self):
        html, _ = _render_guide("## Archiver — `POST /api/v1/offres/archiver`")

        assert (
            '<span class="fr-badge fr-badge--sm fr-badge--no-icon fr-badge--success">'
            "POST</span> <code>/api/v1/offres/archiver</code>"
        ) in html

    def test_shows_route_method_as_badge_at_start_of_table_cell(self):
        html, _ = _render_guide(
            "| Route | Exemple |\n| --- | --- |\n"
            "| `GET /api/guide.md` | ex. `GET /api/v1/offres` |"
        )

        assert 'fr-badge--info">GET</span> <code>/api/guide.md</code>' in html
        assert "ex. <code>GET /api/v1/offres</code>" in html

    def test_leaves_routes_in_paragraphs_as_code(self):
        html, _ = _render_guide("Appelez `GET /api/v1/offres`.")

        assert "<code>GET /api/v1/offres</code>" in html
        assert "fr-badge" not in html

    def test_suffixes_duplicate_anchors(self):
        html, toc_items = _render_guide("## Réponses\n\n## Réponses\n\n## Réponses")

        assert [item["link"] for item in toc_items] == [
            "#reponses",
            "#reponses_1",
            "#reponses_2",
        ]
        assert '<h2 id="reponses_1" class="fr-h2">' in html

    def test_adds_anchor_without_menu_entry_below_level_3(self):
        html, toc_items = _render_guide("## Titre\n\n#### Détail")

        assert toc_items == [{"label": "Titre", "link": "#titre"}]
        assert '<h4 id="detail">Détail</h4>' in html

    def test_adds_dsfr_class_to_horizontal_rules(self):
        html, _ = _render_guide("Avant\n\n---\n\nAprès")

        assert '<hr class="fr-hr fr-my-4w" />' in html

    def test_wraps_tables_in_dsfr_containers(self):
        html, _ = _render_guide("| Code | Sens |\n| --- | --- |\n| 200 | OK |")

        assert '<div class="fr-table__content"><table>' in html


class TestTermsView:
    def test_page_loads_successfully(self, db, client: Client):
        response = client.get(reverse("pages:terms"))

        assert response.status_code == HTTPStatus.OK
        assert "pages/terms.html" in [t.name for t in response.templates]


class TestAccessibilityView:
    def test_page_loads_successfully(self, db, client: Client):
        response = client.get(reverse("pages:accessibility"))

        assert response.status_code == HTTPStatus.OK
        assert "pages/accessibility.html" in [t.name for t in response.templates]


class TestPrivacyView:
    def test_page_loads_successfully(self, db, client: Client):
        response = client.get(reverse("pages:privacy"))

        assert response.status_code == HTTPStatus.OK
        assert "pages/privacy.html" in [t.name for t in response.templates]


class TestLegalNoticesView:
    def test_page_loads_successfully(self, db, client: Client):
        response = client.get(reverse("pages:legal_notices"))

        assert response.status_code == HTTPStatus.OK
        assert "pages/legal_notices.html" in [t.name for t in response.templates]


CHOISIR_LE_SERVICE_PUBLIC_URL = "https://choisirleservicepublic.gouv.fr/"
CHOISIR_LE_SERVICE_PUBLIC_LINKS = 2  # bandeau + bouton principal


class TestHomeView:
    def test_displays_product_paused_notice(self, db, client: Client):
        content = client.get(reverse("pages:home")).content.decode()

        assert "Produit en pause" in content

    def test_ctas_open_choisir_le_service_public_in_new_tab(self, db, client: Client):
        content = client.get(reverse("pages:home")).content.decode()

        links = [
            tag
            for tag in re.findall(r"<a\b[^>]*>", content)
            if f'href="{CHOISIR_LE_SERVICE_PUBLIC_URL}"' in tag
        ]

        assert "Visiter Choisir le Service Public" in content
        assert len(links) == CHOISIR_LE_SERVICE_PUBLIC_LINKS
        assert all('target="_blank"' in tag for tag in links)
        assert all(re.search(r'rel="[^"]*\bnoopener\b', tag) for tag in links)

    def test_no_longer_links_to_cv_upload(self, db, client: Client):
        content = client.get(reverse("pages:home")).content.decode()

        assert f'href="{reverse("candidate:cv_upload")}"' not in content
        for label in (
            "Analyser mon CV",
            "Découvrir toutes les opportunités",
            "Voir les opportunités faites pour moi",
        ):
            assert label not in content

    def test_notice_is_not_displayed_on_other_pages(self, db, client: Client):
        content = client.get(reverse("pages:legal_notices")).content.decode()

        assert "Produit en pause" not in content

    def test_keeps_admin_notice_alongside_product_paused_notice(
        self, db, client: Client
    ):
        DsfrConfig.objects.create(notice_title="Maintenance programmée")

        content = client.get(reverse("pages:home")).content.decode()

        assert "Maintenance programmée" in content
        assert "Produit en pause" in content
