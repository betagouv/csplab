import re
from http import HTTPStatus

import pytest
from django.core.files.base import ContentFile
from wagtail.blocks.struct_block import StructBlockValidationError
from wagtail.images.models import Image
from wagtail.models import Site

from presentation.editorial.blocks import (
    FREE_PAGE_BLOCKS,
    ImageBlock,
    TableBlock,
    TextBlock,
)
from presentation.editorial.models import FreePage


def _free_page(body):
    root = Site.objects.get(is_default_site=True).root_page
    return root.add_child(
        instance=FreePage(title="Page", slug="page-test", body=body, live=True)
    )


def _headings(html):
    return re.findall(r"<(h[1-6])[ >]", html)


@pytest.fixture
def image(db):
    return Image.objects.create(
        title="x",
        file=ContentFile(
            b"GIF89a\x01\x00\x01\x00\x80\x00\x00\x00\x00\x00\xff\xff\xff!\xf9\x04"
            b"\x01\x00\x00\x00\x00,\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02D\x01\x00;",
            name="x.gif",
        ),
        width=1,
        height=1,
    )


def test_page_offers_the_thirteen_block_types():
    assert [name for name, _ in FREE_PAGE_BLOCKS] == [
        "section_title",
        "banner",
        "accordion",
        "table",
        "text",
        "image",
        "quote",
        "alert",
        "cards",
        "tiles",
        "buttons",
        "highlight",
        "key_figures",
    ]


def test_every_block_has_a_clear_name_help_and_group():
    for _, block in FREE_PAGE_BLOCKS:
        assert block.label
        assert block.meta.help_text
        assert block.meta.icon
        assert block.meta.group in {
            "Structure",
            "Contenu",
            "Navigation",
            "Mise en valeur",
        }


def test_every_block_is_previewable_and_renders_its_preview_value():
    for _, block in FREE_PAGE_BLOCKS:
        assert block.is_previewable
        html = block.render(block.get_preview_value(), {"level": 2})
        assert html.strip()


def test_rich_text_offers_no_heading():
    assert TextBlock().features == ["bold", "italic", "ol", "ul", "link"]


@pytest.mark.django_db
def test_image_without_alt_nor_decorative_flag_is_refused(image):
    block = ImageBlock()
    value = block.normalize(
        {"image": image, "alt": "", "decorative": False, "caption": ""}
    )

    with pytest.raises(StructBlockValidationError):
        block.clean(value)


@pytest.mark.django_db
@pytest.mark.parametrize(("alt", "decorative"), [("Un bâtiment", False), ("", True)])
def test_image_with_alt_or_decorative_flag_is_accepted(image, alt, decorative):
    block = ImageBlock()
    value = block.normalize(
        {"image": image, "alt": alt, "decorative": decorative, "caption": ""}
    )

    block.clean(value)


@pytest.mark.django_db
def test_decorative_image_is_rendered_with_empty_alt(client, image):
    page = _free_page(
        [
            (
                "image",
                {"image": image, "alt": "ignoré", "decorative": True, "caption": ""},
            )
        ]
    )

    html = client.get(page.get_url()).content.decode()

    assert 'alt=""' in html
    assert "ignoré" not in html


def test_table_rows_must_match_header_width():
    block = TableBlock()
    value = block.normalize({"caption": "T", "header": ["a", "b"], "rows": [["1"]]})

    with pytest.raises(StructBlockValidationError):
        block.clean(value)


def test_table_cells_are_escaped():
    block = TableBlock()
    value = block.normalize(
        {"caption": "T", "header": ["<b>h</b>"], "rows": [["<script>x</script>"]]}
    )

    html = block.render(value)

    assert "<script>" not in html
    assert "&lt;script&gt;" in html
    assert "<b>h</b>" not in html


@pytest.mark.django_db
def test_heading_levels_follow_the_structure(client):
    page = _free_page(
        [
            (
                "banner",
                {"title": "Accroche", "text": "", "button_label": "", "button_url": ""},
            ),
            ("section_title", {"title": "Section"}),
            (
                "cards",
                {
                    "cards": [
                        {"title": "Carte", "description": "d", "url": "https://a.fr/"}
                    ]
                },
            ),
            ("accordion", {"entries": [{"title": "Volet", "content": "<p>x</p>"}]}),
        ]
    )

    response = client.get(page.get_url())

    assert response.status_code == HTTPStatus.OK
    content = response.content.decode()
    main = content[content.index('<main id="content">') :]
    assert _headings(main)[:5] == ["h1", "h2", "h2", "h3", "h3"]


@pytest.mark.django_db
def test_headings_without_section_title_start_at_level_two(client):
    page = _free_page(
        [
            (
                "cards",
                {
                    "cards": [
                        {"title": "Carte", "description": "d", "url": "https://a.fr/"}
                    ]
                },
            )
        ]
    )

    response = client.get(page.get_url())

    content = response.content.decode()
    main = content[content.index('<main id="content">') :]
    assert _headings(main)[:2] == ["h1", "h2"]
