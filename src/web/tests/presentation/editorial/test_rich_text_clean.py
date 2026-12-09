from html.parser import HTMLParser

import pytest
from wagtail.models import Site
from wagtail.rich_text import RichText

from presentation.editorial.blocks import FREE_PAGE_BLOCKS
from presentation.editorial.models import FreePage
from presentation.editorial.page_import import _clean_blocks
from presentation.editorial.rich_text import clean_rich_html

BLOCKS = dict(FREE_PAGE_BLOCKS)
PAYLOAD = (
    "<script>alert(1)</script><img src=x onerror=alert(2)>"
    '<b onclick="x()">gras</b><a href="javascript:alert(3)">lien</a>'
)
EXTERNAL_URL = "https://exemple.fr/"


class _Markup(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []
        self.attributes = []

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)
        self.attributes += attrs


def _dangers(html):
    markup = _Markup()
    markup.feed(html)
    found = [f"<{tag}>" for tag in markup.tags if tag in {"script", "img"}]
    found += [name for name, _ in markup.attributes if name.startswith("on")]
    found += [
        f'href="{value}"'
        for name, value in markup.attributes
        if name == "href" and value.strip().lower().startswith("javascript:")
    ]
    return found


def _page(body=None):
    root = Site.objects.get(is_default_site=True).root_page
    return root.add_child(
        instance=FreePage(title="Cible", slug="cible", body=body or [], live=True)
    )


def test_clean_removes_script_event_attributes_and_javascript_links():
    assert _dangers(PAYLOAD) != []
    assert _dangers(clean_rich_html(PAYLOAD)) == []


def test_clean_keeps_the_formatting_of_the_editor():
    html = (
        "<p><b>gras</b> et <i>italique</i></p><ul><li>a</li></ul><ol><li>b</li></ol>"
        f'<p><a href="{EXTERNAL_URL}">externe</a> '
        '<a href="mailto:contact@exemple.fr">courriel</a> '
        '<a linktype="page" id="12">interne</a></p>'
    )

    cleaned = clean_rich_html(html)

    assert cleaned == html


@pytest.mark.parametrize(
    "href", ["data:text/html;base64,PHNjcmlwdD4=", "vbscript:x", "ftp://exemple.fr/"]
)
def test_clean_drops_href_schemes_other_than_http_https_and_mailto(href):
    assert "href" not in clean_rich_html(f'<a href="{href}">x</a>')


def test_import_cleans_text_and_accordion_content():
    children, errors = _clean_blocks(
        [
            {"type": "text", "value": PAYLOAD},
            {
                "type": "accordion",
                "value": {"entries": [{"title": "Volet", "content": PAYLOAD}]},
            },
        ]
    )

    stored = [
        children[0][1].source,
        children[1][1]["entries"][0]["content"].source,
    ]
    assert errors == []
    assert [_dangers(source) for source in stored] == [[], []]
    assert all("gras" in source for source in stored)


@pytest.mark.parametrize(
    ("kind", "value"),
    [
        ("text", RichText(PAYLOAD)),
        ("accordion", {"entries": [{"title": "Volet", "content": PAYLOAD}]}),
    ],
)
def test_render_cleans_content_already_stored_with_dangerous_html(kind, value):
    block = BLOCKS[kind]
    if kind == "accordion":
        value = block.to_python(value)

    html = block.render(value)

    assert _dangers(html) == []
    assert "gras" in html


@pytest.mark.django_db
def test_render_keeps_formatting_external_and_internal_links():
    target = _page()
    source = (
        "<p><b>gras</b> <i>italique</i></p><ul><li>un</li></ul><ol><li>deux</li></ol>"
        f'<p><a href="{EXTERNAL_URL}">externe</a> '
        f'<a linktype="page" id="{target.id}">interne</a></p>'
    )

    html = BLOCKS["text"].render(RichText(source))

    assert "<b>gras</b>" in html
    assert "<i>italique</i>" in html
    assert "<ul><li>un</li></ul>" in html
    assert "<ol><li>deux</li></ol>" in html
    assert f'<a href="{EXTERNAL_URL}">externe</a>' in html
    assert f'<a href="{target.url}">interne</a>' in html


@pytest.mark.parametrize(
    ("kind", "value"),
    [
        ("alert", {"kind": "info", "title": PAYLOAD, "text": PAYLOAD}),
        ("highlight", {"text": PAYLOAD}),
        (
            "cards",
            {
                "cards": [
                    {"title": PAYLOAD, "description": PAYLOAD, "url": EXTERNAL_URL}
                ]
            },
        ),
        (
            "tiles",
            {
                "tiles": [
                    {"title": PAYLOAD, "description": PAYLOAD, "url": EXTERNAL_URL}
                ]
            },
        ),
        ("quote", {"text": PAYLOAD, "author": PAYLOAD, "source": PAYLOAD}),
    ],
)
def test_blocks_without_rich_text_escape_the_payload(kind, value):
    block = BLOCKS[kind]

    html = block.render(block.to_python(value))

    assert _dangers(html) == []
    assert "&lt;script&gt;" in html
