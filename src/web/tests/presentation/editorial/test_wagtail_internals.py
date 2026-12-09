"""Registre des dépendances de notre code envers des détails internes de Wagtail.

Règle : on ne s'appuie que sur l'interface publique et documentée de Wagtail
(bornes actuelles : wagtail>=8.1,<9.0). Chaque exception est listée ici avec un test
sentinelle qui échoue, avec un message clair, quand le détail interne disparaît.
Un test = une dépendance : il dit de quoi on dépend et ce qui casse.

Dépendances documentées, donc sans sentinelle propre : les hooks
(`construct_main_menu`, `construct_homepage_summary_items`, `register_admin_urls`,
`register_admin_menu_item`), les blocs de gabarit de marque (`branding_*`, `extra_css`),
le gabarit global d'aperçu de bloc `wagtailcore/shared/block_preview.html`,
`preview_value`, `label_format` et `collapsed`.
"""

import json
import re
from collections import Counter
from html.parser import HTMLParser
from http import HTTPStatus
from pathlib import Path
from uuid import uuid4

import pytest
import wagtail
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import Client, RequestFactory
from django.urls import reverse
from wagtail import blocks, hooks
from wagtail.admin.menu import admin_menu
from wagtail.models import Site
from wagtail.rich_text import features

from presentation.editorial import wagtail_hooks
from presentation.editorial.blocks import FREE_PAGE_BLOCKS
from presentation.editorial.models import FreePage
from presentation.editorial.rich_text import ALLOWED_ATTRIBUTES, ALLOWED_TAGS

pytestmark = pytest.mark.filterwarnings(
    "error::wagtail.utils.deprecation.RemovedInWagtail90Warning",
    "error::wagtail.utils.deprecation.RemovedInWagtail100Warning",
)

WAGTAIL_DIR = Path(wagtail.__file__).parent
ADMIN_STATIC = WAGTAIL_DIR / "admin" / "static" / "wagtailadmin"
EDITORIAL_JS = (
    Path(__file__).parents[3] / "presentation/static/editorial/admin-defaults.js"
)
BLOCKS = dict(FREE_PAGE_BLOCKS)


def _static_text(folder: str, suffix: str) -> str:
    return "\n".join(
        path.read_text(encoding="utf-8", errors="ignore")
        for path in (ADMIN_STATIC / folder).rglob(f"*{suffix}")
    )


def _user(**fields):
    return get_user_model().objects.create_user(
        username=uuid4(), email=f"{uuid4().hex[:8]}@example.com", **fields
    )


@pytest.fixture
def superuser_client(db):
    client = Client()
    client.force_login(_user(is_staff=True, is_superuser=True))
    return client


@pytest.fixture
def free_page(db):
    root = Site.objects.get(is_default_site=True).root_page
    return root.add_child(
        instance=FreePage(title="Page", slug="page-test", body=[], live=True)
    )


# --- 1. static/editorial/admin-defaults.js -----------------------------------------


@pytest.mark.parametrize(
    ("folder", "suffix", "needle"),
    [
        ("js", ".js", "wagtail:side-panel-open"),
        ("js", ".js", "wagtail:preview-panel-device"),
        ("js", ".js", "wagtail:side-panel-width"),
        ("css", ".css", "w-theme-system"),
        ("css", ".css", "w-theme-light"),
    ],
)
def test_admin_defaults_js_strings_still_exist_in_wagtail_assets(
    folder, suffix, needle
):
    """admin-defaults.js dépend de ces chaînes internes (clés localStorage de
    l'aperçu et classes de thème). Si Wagtail les renomme, l'aperçu cesse de
    s'ouvrir seul et le thème clair n'est plus forcé, sans aucune erreur."""
    assert needle in EDITORIAL_JS.read_text(), (
        f"{needle!r} n'est plus dans admin-defaults.js : mettre ce test à jour."
    )
    assert needle in _static_text(folder, suffix), (
        f"Wagtail {wagtail.__version__} ne contient plus {needle!r} dans ses "
        f"fichiers {suffix} : adapter static/editorial/admin-defaults.js."
    )


def test_admin_page_still_serves_the_system_theme_class_and_color_scheme_meta(
    superuser_client,
):
    """admin-defaults.js remplace la classe w-theme-system de <html> et lit
    <meta name="color-scheme"> : sans eux, le fond sombre revient pour qui a un
    système en mode sombre."""
    html = superuser_client.get(reverse("wagtailadmin_home")).content.decode()

    assert "w-theme-system" in html, "Wagtail n'émet plus la classe w-theme-system."
    assert 'name="color-scheme"' in html, "Wagtail n'émet plus la balise color-scheme."


def test_edit_screen_still_exposes_the_preview_panel_name_used_as_default(
    superuser_client, free_page
):
    """La clé wagtail:side-panel-open reçoit la valeur « preview » : c'est le nom
    du panneau d'aperçu. Renommé, l'aperçu ne s'ouvrirait plus d'office."""
    html = superuser_client.get(
        reverse("wagtailadmin_pages:edit", args=[free_page.id])
    ).content.decode()

    assert 'data-side-panel-toggle="preview"' in html


def test_admin_defaults_js_page_filter_matches_the_edit_and_add_urls():
    """admin-defaults.js n'ouvre l'aperçu que sur /pages/<id>/edit/ et
    /pages/add/<app>/<modèle>/<parent>/. Si Wagtail change ces chemins, le
    réglage cesse de s'appliquer."""
    source = EDITORIAL_JS.read_text()
    found = re.search(r"!/(.+)/\.test\(location\.pathname\)", source)
    assert found, "Le filtre d'URL n'est plus lisible dans admin-defaults.js."
    pattern = re.compile(found.group(1))

    edit = reverse("wagtailadmin_pages:edit", args=[7])
    add = reverse("wagtailadmin_pages:add", args=["editorial", "freepage", 2])

    assert pattern.search(edit), f"Le filtre ne reconnaît plus {edit}"
    assert pattern.search(add), f"Le filtre ne reconnaît plus {add}"
    assert not pattern.search(reverse("wagtailadmin_home"))


# --- 2. templates/wagtailadmin/home/account_summary.html ---------------------------


def test_home_template_still_includes_the_account_summary_we_replace():
    """Aucun hook public n'agit sur le bloc « Mon compte » de l'accueil : on
    remplace le gabarit wagtailadmin/home/account_summary.html en entier (pour
    retirer le lien vers le guide de l'éditeur). Si wagtailadmin/home.html cesse
    de l'inclure, notre remplacement devient silencieusement inutile."""
    home = (WAGTAIL_DIR / "admin/templates/wagtailadmin/home.html").read_text()

    assert 'include "wagtailadmin/home/account_summary.html"' in home


def test_replaced_account_summary_renders_without_the_editor_guide_link(
    superuser_client,
):
    """Notre gabarit utilise {% avatar %}, le filtre user_display_name et l'URL
    wagtailadmin_account : si l'un disparaît, l'accueil de l'admin plante."""
    response = superuser_client.get(reverse("wagtailadmin_home"))
    html = response.content.decode()

    assert response.status_code == HTTPStatus.OK
    assert f'href="{reverse("wagtailadmin_account")}"' in html
    assert "Mon compte" in html
    assert "editor guide" not in html


def test_documents_summary_item_still_identified_by_its_template_name(db):
    """Notre hook retire de l'accueil le compteur de documents en testant
    « documents » dans item.template_name. Si Wagtail renomme ce gabarit, le
    compteur réapparaît pour les rédacteurs."""
    request = RequestFactory().get("/")
    request.user = _user(is_staff=True)
    items: list = []

    for hook in hooks.get_hooks("construct_homepage_summary_items"):
        if hook is not wagtail_hooks.hide_documents_summary_for_editors:
            hook(request, items)

    assert any("documents" in item.template_name for item in items), (
        "Plus aucun élément de résumé dont le gabarit contient « documents » : "
        "adapter hide_documents_summary_for_editors."
    )
    wagtail_hooks.hide_documents_summary_for_editors(request, items)
    assert not any("documents" in item.template_name for item in items)


# --- 3. noms des entrées retirées du menu ------------------------------------------


def test_main_menu_still_has_the_items_hidden_for_editors(db):
    """construct_main_menu retire ces noms pour les rédacteurs. Si Wagtail en
    renomme un, l'entrée réapparaît sans erreur."""
    expected = {"documents", "snippets", "reports", "help"}
    assert wagtail_hooks.EDITOR_HIDDEN_MENU_ITEMS == expected, (
        "La liste des entrées retirées a changé : mettre à jour ce registre."
    )
    request = RequestFactory().get("/")
    request.user = _user(is_staff=True, is_superuser=True)

    names = {item.name for item in admin_menu.menu_items_for_request(request)}

    assert expected <= names, f"Entrées absentes du menu Wagtail : {expected - names}"


# --- 4. erreurs de validation des blocs --------------------------------------------


def test_block_validation_errors_still_expose_as_json_data():
    """page_import.py lit as_json_data() des erreurs de bloc (clés « messages » et
    « blockErrors ») pour dire quel champ est faux. Sans elle, les messages
    perdent leur chemin (bloc, position, champ)."""
    for error_class in (
        blocks.StructBlockValidationError,
        blocks.ListBlockValidationError,
        blocks.StreamBlockValidationError,
    ):
        assert hasattr(error_class, "as_json_data"), (
            f"{error_class.__name__} n'a plus as_json_data : adapter _error_data."
        )

    error = blocks.StructBlockValidationError(
        block_errors={"title": ValidationError("Obligatoire")}
    )

    assert error.as_json_data() == {
        "blockErrors": {"title": {"messages": ["Obligatoire"]}}
    }


# --- 5. fonctions de l'éditeur de texte riche --------------------------------------


@pytest.mark.parametrize("feature", ["bold", "italic", "ol", "ul", "link"])
def test_rich_text_editor_features_are_still_registered(feature):
    """RICH_TEXT_FEATURES (blocks.py) nomme ces fonctions. Si Wagtail en retire ou
    renomme une, le bouton disparaît de l'éditeur sans erreur."""
    assert features.get_editor_plugin("draftail", feature) is not None, (
        f"La fonction d'éditeur « {feature} » n'est plus enregistrée dans Draftail."
    )


class _Markup(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags: Counter = Counter()
        self.attributes: set = set()

    def handle_starttag(self, tag, attrs):
        self.tags[tag] += 1
        self.attributes |= {(tag, name) for name, _ in attrs}


def _styled_block(key, text, kind="unstyled", styles=(), entities=()):
    return {
        "key": key,
        "text": text,
        "type": kind,
        "depth": 0,
        "inlineStyleRanges": [
            {"offset": 0, "length": len(text), "style": style} for style in styles
        ],
        "entityRanges": [
            {"offset": 0, "length": len(text), "key": entity} for entity in entities
        ],
    }


def test_editor_output_stays_inside_the_html_we_keep_when_cleaning():
    """clean_rich_html (rich_text.py) ne garde que certaines balises et attributs.
    Si l'éditeur de Wagtail émet autre chose pour gras, italique, listes ou liens
    (balise ou attribut nouveaux), le nettoyage le retirerait en silence."""
    state = {
        "blocks": [
            _styled_block("a", "gras", styles=["BOLD"]),
            _styled_block("b", "italique", styles=["ITALIC"]),
            _styled_block("c", "puce", kind="unordered-list-item"),
            _styled_block("d", "numéro", kind="ordered-list-item"),
            _styled_block("e", "externe", entities=[0]),
            _styled_block("f", "interne", entities=[1]),
        ],
        "entityMap": {
            "0": {
                "type": "LINK",
                "mutability": "MUTABLE",
                "data": {"url": "https://exemple.fr/"},
            },
            "1": {
                "type": "LINK",
                "mutability": "MUTABLE",
                "data": {"id": 3, "url": "/x/", "parentId": 2},
            },
        },
    }
    widget = BLOCKS["text"].field.widget

    stored = widget.value_from_datadict({"f": json.dumps(state)}, {}, "f")

    markup = _Markup()
    markup.feed(stored)
    # data-block-key est retiré à dessein : il n'a pas d'effet sur l'affichage.
    allowed_attributes = {
        (tag, name) for tag, names in ALLOWED_ATTRIBUTES.items() for name in names
    }
    emitted = {
        (tag, name) for tag, name in markup.attributes if name != "data-block-key"
    }
    assert set(markup.tags) <= ALLOWED_TAGS, (
        f"L'éditeur émet des balises que le nettoyage retire : "
        f"{set(markup.tags) - ALLOWED_TAGS}"
    )
    assert emitted <= allowed_attributes, (
        f"Attributs émis par l'éditeur et retirés par le nettoyage : "
        f"{emitted - allowed_attributes}"
    )
    assert 'linktype="page"' in stored, "Le lien interne n'est plus stocké en linktype."


# --- 6. autres dépendances internes ------------------------------------------------


def test_stream_value_can_still_be_built_from_the_page_stream_block():
    """page_import.py construit le corps de la page avec
    FreePage.body.field.stream_block : attribut interne de StreamField."""
    stream_block = FreePage.body.field.stream_block

    assert isinstance(stream_block, blocks.StreamBlock)
    assert blocks.StreamValue(stream_block, []) is not None


def test_list_block_storage_format_is_still_type_value_pairs():
    """rich_text.py (clean_block_value) parcourt la forme stockée des listes :
    [{"type": "item", "value": ..., "id": ...}] puis des structures en dict. Si
    Wagtail change ce format de stockage, le nettoyage à l'import saute les
    champs sans erreur."""
    block = BLOCKS["accordion"]
    value = block.to_python({"entries": [{"title": "t", "content": "<p>c</p>"}]})

    prep = block.get_prep_value(value)

    entry = prep["entries"][0]
    assert {"type", "value"} <= set(entry), f"Format de liste inattendu : {entry}"
    assert entry["type"] == "item"
    assert isinstance(entry["value"]["content"], str)


def test_admin_url_names_we_reverse_still_exist():
    """Nos gabarits, hooks et vues retournent ces noms d'URL d'admin."""
    assert reverse("wagtailadmin_home")
    assert reverse("wagtailadmin_account")
    assert reverse("wagtailadmin_pages:edit", args=[1])
    assert reverse("wagtailadmin_pages:add", args=["editorial", "freepage", 1])


@pytest.mark.parametrize(
    "variable",
    [
        "--w-color-primary-hue",
        "--w-color-primary-saturation",
        "--w-color-primary-lightness",
        "--w-color-primary-200-hue",
        "--w-color-primary-200-saturation",
        "--w-color-primary-200-lightness",
        "--w-color-secondary-hue",
        "--w-color-secondary-saturation",
        "--w-color-secondary-lightness",
    ],
)
def test_admin_css_color_variables_still_exist(variable):
    """static/editorial/admin.css recolore l'admin avec ces variables CSS. Si
    Wagtail les renomme, les couleurs du site disparaissent sans erreur."""
    assert variable in _static_text("css", ".css"), (
        f"Wagtail {wagtail.__version__} ne définit plus {variable} : "
        "adapter static/editorial/admin.css."
    )
