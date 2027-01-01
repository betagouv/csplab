import re
from collections.abc import Iterator
from http import HTTPStatus
from urllib.parse import unquote, urlsplit

import pytest
from django.conf import settings
from django.urls import reverse
from markdown_it import MarkdownIt

from config.api_docs import read_api_doc

_HTTP_METHODS = {"get", "post", "put", "patch", "delete"}
_HTML_ID = re.compile(r'\sid="([^"]+)"')


def _descriptions(node) -> Iterator[str]:
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "description" and isinstance(value, str):
                yield value
            else:
                yield from _descriptions(value)
    elif isinstance(node, list):
        for item in node:
            yield from _descriptions(item)


def _links(markdown: str) -> set[str]:
    return {
        str(child.attrs["href"])
        for token in MarkdownIt("commonmark").enable("table").parse(markdown)
        for child in token.children or []
        if child.type == "link_open"
    }


def _redoc_anchors(schema: dict) -> set[str]:
    tags = {f"tag/{tag['name']}" for tag in schema["tags"]}
    operations = {
        f"tag/{tag}/operation/{operation['operationId']}"
        for path_item in schema["paths"].values()
        for method, operation in path_item.items()
        if method in _HTTP_METHODS
        for tag in operation["tags"]
    }
    return tags | operations


@pytest.fixture
def schema(db, client) -> dict:
    return client.get(reverse("api:public_schema")).json()


@pytest.fixture
def broken_links(client, schema):
    redoc = reverse("api:redoc")
    guide = reverse("pages:api_guide")

    def _broken(links: set[str], page: str) -> list[str]:
        anchors: dict[str, set[str] | None] = {redoc: _redoc_anchors(schema)}
        broken = []
        for link in sorted(links):
            url = urlsplit(link)
            if url.scheme or url.netloc or not (url.path or url.fragment):
                continue
            path = url.path or page
            if path == guide and not url.fragment:
                broken.append(link)
                continue
            if path.startswith(settings.STATIC_URL):
                continue
            if path not in anchors:
                response = client.get(path)
                anchors[path] = (
                    set(_HTML_ID.findall(response.content.decode()))
                    if response.status_code == HTTPStatus.OK
                    else None
                )
            page_anchors = anchors[path]
            if page_anchors is None or (
                url.fragment and unquote(url.fragment) not in page_anchors
            ):
                broken.append(link)
        return broken

    return _broken


def test_redoc_links_lead_to_existing_sections(schema, broken_links):
    links = {
        link for description in _descriptions(schema) for link in _links(description)
    }

    assert any(link.startswith(f"{reverse('pages:api_guide')}#") for link in links)
    assert any(link.startswith("#tag/") for link in links)
    assert broken_links(links, reverse("api:redoc")) == []


def test_guide_links_lead_to_existing_sections(broken_links):
    guide = read_api_doc(settings.STATIC_DIR / "api" / "guide_api.md")

    assert broken_links(_links(guide), reverse("pages:api_guide")) == []


def test_changelog_links_lead_to_existing_sections(client, db, broken_links):
    page = reverse("pages:api_changelog")
    changelog = client.get(reverse("api:changelog_markdown")).content.decode()
    links = {link.removeprefix("http://testserver") for link in _links(changelog)}

    assert broken_links(links, page) == []


@pytest.mark.parametrize(
    "link",
    [
        "#tag/token/operation/unknown",
        "/pages/guide_api",
        "/pages/guide_api#",
        "/pages/guide_api#unknown",
        "/pages/unknown",
    ],
)
def test_broken_links_are_detected(broken_links, link):
    assert broken_links({link}, reverse("api:redoc")) == [link]
