import re
from http import HTTPStatus

import pytest
from django.template.loader import render_to_string
from django.test import Client
from django.urls import reverse
from wagtail.models import Site

from presentation.editorial.models import NewsIndexPage


@pytest.fixture
def news_index(db):
    root = Site.objects.get(is_default_site=True).root_page
    return root.add_child(
        instance=NewsIndexPage(title="Actualités", slug="actualites", live=True)
    )


def _navigation(html: str) -> list[tuple[str, str, str]]:
    nav = re.search(r'<nav class="fr-nav".*?</nav>', html, re.DOTALL)
    assert nav
    return re.findall(
        r'<a class="fr-nav__link"\s+href="([^"]*)"\s*(aria-current="page")?\s*>'
        r"([^<]*)</a>",
        nav.group(0),
    )


def test_main_navigation_lists_the_four_entries(client: Client, news_index):
    response = client.get(reverse("pages:home"))

    assert response.status_code == HTTPStatus.OK
    assert [
        (href, label) for href, _, label in _navigation(response.content.decode())
    ] == [
        (reverse("pages:home"), "Accueil"),
        (reverse("pages:offers"), "Offres d'emploi"),
        (news_index.url, "Actualités"),
        (f"{reverse('pages:home')}#territoires", "Territoires"),
    ]


@pytest.mark.parametrize(
    ("url_name", "label"),
    [("pages:home", "Accueil"), ("pages:offers", "Offres d'emploi")],
)
def test_main_navigation_marks_the_current_page(
    client: Client, news_index, url_name, label
):
    response = client.get(reverse(url_name))

    current = [
        entry_label
        for _, current, entry_label in _navigation(response.content.decode())
        if current
    ]
    assert current == [label]


def test_home_has_the_anchor_targeted_by_the_territories_entry(
    client: Client, news_index
):
    response = client.get(reverse("pages:home"))

    assert 'id="territoires"' in response.content.decode()


def test_main_navigation_marks_the_news_page_as_current(client: Client, news_index):
    response = client.get(news_index.url)

    current = [
        label for _, current, label in _navigation(response.content.decode()) if current
    ]
    assert current == ["Actualités"]


def test_main_navigation_falls_back_when_the_news_page_is_missing(client: Client, db):
    response = client.get(reverse("pages:home"))

    hrefs = [href for href, _, _ in _navigation(response.content.decode())]
    assert hrefs[2] == "/actualites/"


def test_main_navigation_does_not_query_the_database_without_a_request(
    db, django_assert_num_queries
):
    with django_assert_num_queries(0):
        html = render_to_string("partials/header.html")

    assert 'href="/actualites/"' in html
    assert "aria-current" not in html


def test_editorial_space_link_opens_the_wagtail_login_page(client: Client, db):
    response = client.get(reverse("pages:home"))

    assert (
        'href="/cockpit-facile/login/?next=/cockpit-facile/">Espace éditorial</a>'
        in response.content.decode()
    )
