import json
from http import HTTPStatus
from io import StringIO

import pytest
from django.core.management import call_command
from django.core.management.base import CommandError
from PIL import Image as PilImage
from wagtail.images.models import Image
from wagtail.models import Page, Site

from presentation.editorial.models import FreePage, NewsIndexPage
from presentation.editorial.page_import import ImportPageError, import_page, read_json

BANNER = {"type": "banner", "valeur": {"title": "Salon"}}


def _page(*blocs, **extra):
    return {"titre": "Salon de Nantes", "blocs": list(blocs), **extra}


def _errors(data, **kwargs):
    with pytest.raises(ImportPageError) as raised:
        import_page(data, **kwargs)
    return raised.value.errors


@pytest.fixture
def home(db):
    return Site.objects.get(is_default_site=True).root_page


@pytest.fixture
def picture(tmp_path):
    path = tmp_path / "salon.png"
    PilImage.new("RGB", (40, 30), (0, 0, 145)).save(path)
    return path


def test_creates_an_unpublished_draft_under_the_home_page(home):
    page = import_page(_page(BANNER))

    assert (page.live, page.get_parent().pk, page.slug) == (
        False,
        home.pk,
        "salon-de-nantes",
    )
    assert [block.block_type for block in page.body] == ["banner"]
    assert page.revisions.count() == 1


def test_draft_is_not_served_publicly(client, home):
    page = import_page(_page(BANNER))

    assert client.get(f"/{page.slug}/").status_code == HTTPStatus.NOT_FOUND


def test_creates_the_page_under_the_given_parent(home):
    parent = home.add_child(instance=Page(title="Dossiers", slug="dossiers"))

    page = import_page(_page(BANNER, parent="dossiers"))

    assert page.get_parent().pk == parent.pk


def test_refuses_a_parent_that_cannot_hold_a_free_page(home):
    home.add_child(instance=NewsIndexPage(title="Actualités", slug="actualites"))

    assert _errors(_page(BANNER, parent="actualites")) == [
        "Une page libre ne peut pas être créée sous « Actualités »."
    ]
    assert FreePage.objects.count() == 0


def test_unknown_parent_is_reported(db):
    assert _errors(_page(BANNER, parent="absent")) == [
        "Parent introuvable : aucune page de slug « absent »."
    ]


def test_slug_already_used_by_a_sibling_is_reported(home):
    import_page(_page(BANNER, slug="salon"))

    errors = _errors(_page(BANNER, slug="salon"))

    assert errors[0].startswith("page")
    assert FreePage.objects.count() == 1


def test_unknown_block_type_names_its_position(db):
    errors = _errors(_page(BANNER, {"type": "carrousel", "valeur": {}}))

    assert errors[0].startswith("Bloc 2 : type inconnu « carrousel »")
    assert "banner" in errors[0]


def test_blocks_without_type_and_value_are_reported(db):
    assert _errors(_page({"type": "banner"})) == [
        "Bloc 1 : attendu un objet avec exactement « type » et « valeur »."
    ]


def test_title_and_blocks_are_mandatory(db):
    assert _errors({}) == [
        "« titre » est obligatoire (texte non vide).",
        "« blocs » est obligatoire (liste non vide).",
    ]


def test_unknown_root_key_is_reported(db):
    assert (
        "Clé inconnue à la racine : « auteur »"
        in _errors({**_page(BANNER), "auteur": "x"})[0]
    )


def test_missing_required_field_names_block_and_field(db):
    errors = _errors(_page({"type": "banner", "valeur": {"text": "sans titre"}}))

    assert len(errors) == 1
    assert errors[0].startswith("Bloc 1 (banner) › title : ")


def test_unknown_field_is_reported_with_the_expected_ones(db):
    errors = _errors(_page({"type": "alert", "valeur": {"title": "x", "couleur": "r"}}))

    assert errors == [
        "Bloc 1 (alert) : champ inconnu « couleur » (champs : kind, title, text)."
    ]


def test_block_rule_is_applied(db):
    errors = _errors(
        _page({"type": "banner", "valeur": {"title": "x", "button_label": "Go"}})
    )

    assert errors == ["Bloc 1 (banner) : Renseignez le libellé et le lien du bouton."]


def test_list_item_errors_carry_the_item_number(db):
    errors = _errors(
        _page(
            {
                "type": "cards",
                "valeur": {
                    "cards": [
                        {"title": "A", "url": "https://a.fr"},
                        {"title": "B", "url": "pas une url"},
                    ]
                },
            }
        )
    )

    assert len(errors) == 1
    assert errors[0].startswith("Bloc 1 (cards) › cards › 2 › url : ")


def test_all_blocks_errors_are_reported_together(db):
    errors = _errors(
        _page(
            {"type": "banner", "valeur": {}},
            {"type": "highlight", "valeur": {}},
        )
    )

    assert [error.split(" › ")[0] for error in errors] == [
        "Bloc 1 (banner)",
        "Bloc 2 (highlight)",
    ]


def test_table_rows_must_match_the_header(db):
    errors = _errors(
        _page(
            {
                "type": "table",
                "valeur": {"caption": "T", "header": ["a", "b"], "rows": [["1"]]},
            }
        )
    )

    assert "autant de cellules que d'en-têtes" in errors[0]


def test_image_is_imported_from_a_file_next_to_the_json(home, picture):
    block = {
        "type": "image",
        "valeur": {
            "image": {"fichier": picture.name, "titre": "Salon"},
            "alt": "Le salon",
        },
    }

    page = import_page(_page(block), base_dir=picture.parent)

    image = Image.objects.get(title="Salon")
    assert (image.width, image.height) == (40, 30)
    assert page.body[0].value["image"] == image


def test_image_is_found_by_title_when_already_in_the_library(home, picture):
    first = {"image": {"fichier": picture.name, "titre": "Salon"}, "alt": "a"}
    import_page(_page({"type": "image", "valeur": first}), base_dir=picture.parent)

    import_page(
        _page(
            {"type": "image", "valeur": {"image": "Salon", "decorative": True}},
            slug="deuxieme",
        )
    )

    assert Image.objects.count() == 1


def test_image_needs_alt_text_or_the_decorative_flag(home, picture):
    errors = _errors(
        _page({"type": "image", "valeur": {"image": {"fichier": picture.name}}}),
        base_dir=picture.parent,
    )

    assert errors[0].startswith("Bloc 1 (image) › alt : ")


def test_missing_image_file_and_unknown_title_are_reported(db, tmp_path):
    errors = _errors(
        _page(
            {
                "type": "image",
                "valeur": {"image": {"fichier": "absent.png"}, "alt": "x"},
            },
            {"type": "image", "valeur": {"image": "Inconnue", "alt": "x"}},
        ),
        base_dir=tmp_path,
    )

    assert "fichier introuvable « absent.png »" in errors[0]
    assert "aucune image de la médiathèque intitulée « Inconnue »" in errors[1]


def test_failed_import_leaves_no_image_nor_page_behind(home, picture):
    block = {"image": {"fichier": picture.name, "titre": "Salon"}, "alt": "a"}

    _errors(
        _page({"type": "image", "valeur": block}, {"type": "banner", "valeur": {}}),
        base_dir=picture.parent,
    )

    assert (Image.objects.count(), FreePage.objects.count()) == (0, 0)


def test_page_link_is_resolved_from_the_slug(home):
    home.add_child(instance=Page(title="Offres", slug="offres-demo", live=True))
    block = {
        "type": "buttons",
        "valeur": {"buttons": [{"label": "Offres", "url": "page:offres-demo"}]},
    }

    page = import_page(_page(block))

    assert page.body[0].value["buttons"][0]["url"].endswith("/offres-demo/")


def test_page_link_to_an_unknown_slug_is_reported(db):
    block = {
        "type": "buttons",
        "valeur": {"buttons": [{"label": "Offres", "url": "page:absente"}]},
    }

    assert (
        "Bloc 1 (buttons) › buttons › 1 › url : aucune page de slug « absente »."
        in _errors(_page(block))
    )


def test_read_json_reports_syntax_errors_with_their_position(tmp_path):
    path = tmp_path / "page.json"
    path.write_text('{"titre": ')

    with pytest.raises(ImportPageError) as raised:
        read_json(path)

    assert raised.value.errors[0].startswith("JSON invalide, ligne 1, colonne ")


def test_read_json_rejects_a_missing_file_and_a_non_object(tmp_path):
    with pytest.raises(ImportPageError, match="Fichier introuvable"):
        read_json(tmp_path / "absent.json")
    path = tmp_path / "liste.json"
    path.write_text("[]")
    with pytest.raises(ImportPageError, match="objet JSON"):
        read_json(path)


def test_command_prints_the_edit_url_of_the_draft(home, tmp_path):
    path = tmp_path / "page.json"
    path.write_text(json.dumps(_page(BANNER)))
    out = StringIO()

    call_command("importer_page_libre", str(path), stdout=out)

    page = FreePage.objects.get()
    assert f"/cockpit-facile/pages/{page.pk}/edit/" in out.getvalue()


def test_command_fails_with_every_error_listed(home, tmp_path):
    path = tmp_path / "page.json"
    blocs = [{"type": "x", "valeur": {}}, {"type": "y", "valeur": {}}]
    path.write_text(json.dumps(_page(*blocs)))

    with pytest.raises(CommandError) as raised:
        call_command("importer_page_libre", str(path))

    assert str(raised.value).count("\n- Bloc") == len(blocs)
