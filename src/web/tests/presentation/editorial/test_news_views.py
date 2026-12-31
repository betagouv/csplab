import logging
import re
from datetime import UTC, datetime, timedelta
from html import unescape
from http import HTTPStatus

import pytest
from django.urls import reverse
from django.utils import timezone

from config.logger_names import LoggerName
from infrastructure.factories.editorial.news_django_factory import NewsDjangoFactory

LIST_URL = "/actualites"
COMPLETE = "mois-de-l-innovation-publique-en-normandie"
MINIMAL = "ouverture-des-inscriptions"
PUBLISHED_AT = datetime(2026, 11, 2, 8, tzinfo=UTC)
LIST_DESCRIPTION = (
    "Les actualités de la fonction publique : événements, métiers et concours."
)


def detail_url(slug: str) -> str:
    return reverse("editorial:news_detail", args=[slug])


def create_thirteen_news(**oldest) -> list[str]:
    ages = (3, 12, 0, 7, 1, 9, 5, 11, 2, 10, 4, 8, 6)
    for age in ages:
        NewsDjangoFactory(
            slug=f"age-{age}",
            published_at=PUBLISHED_AT - timedelta(days=age),
            **(oldest if age == max(ages) else {}),
        )
    return [f"age-{age}" for age in sorted(ages)]


def find(pattern: str, html: str) -> str:
    match = re.search(pattern, html, re.S)
    assert match, pattern
    return match[1]


def main_html(response) -> str:
    assert response.status_code == HTTPStatus.OK
    return find(r"(<main.*</main>)", response.content.decode())


def listed_slugs(response) -> list[str]:
    return re.findall(r'<a href="/actualites/([^"]+)"', main_html(response))


def empty_tags(html: str) -> list[str]:
    return [match[0] for match in re.finditer(r"<(\w+)[^>]*>\s*</\1>", html)]


def editorial_levels(logs) -> list[int]:
    return [
        record.levelno
        for record in logs.records
        if record.name == LoggerName.EDITORIAL.value
    ]


def head(response) -> list[str]:
    html = response.content.decode()
    patterns = (
        r"<title>(.*?)\|",
        r'<meta name="description"\s+content="(.*?)"',
        r'<meta property="og:title"\s+content="(.*?)"',
        r'<meta property="og:description"\s+content="(.*?)"',
    )
    return [unescape(find(pattern, html)).strip() for pattern in patterns]


def test_list_shows_twelve_news_per_page_latest_first(db, client):
    slugs = create_thirteen_news()

    first, second = client.get(LIST_URL), client.get(f"{LIST_URL}?page=2")

    assert listed_slugs(first) == slugs[:12]
    assert listed_slugs(second) == slugs[12:]
    assert 'title="Page 2"' in main_html(first)


def test_pagination_links_lead_to_the_right_pages(db, client):
    NewsDjangoFactory.create_batch(85)

    first = main_html(client.get(LIST_URL))
    middle = main_html(client.get(f"{LIST_URL}?page=4"))

    numbers = r'title="Page ([^"]+)"'
    assert re.findall(numbers, first) == ["1", "2", "7", "8"]
    assert re.findall(numbers, middle) == ["1", "2", "3", "4", "5", "6", "7", "8"]
    links = re.findall(r'href="\?page=(\d+)">(\w+ \w+)<', middle)
    assert links == [
        ("1", "Première page"),
        ("3", "Page précédente"),
        ("5", "Page suivante"),
        ("8", "Dernière page"),
    ]


def test_only_the_displayed_news_are_read(db, client, editorial_logs):
    create_thirteen_news(content={"version": 2})

    client.get(LIST_URL)
    assert editorial_levels(editorial_logs) == []

    client.get(f"{LIST_URL}?page=2")
    assert editorial_levels(editorial_logs) == [logging.ERROR]


def test_missing_list_page_returns_404(db, client):
    NewsDjangoFactory()

    assert client.get(f"{LIST_URL}?page=2").status_code == HTTPStatus.NOT_FOUND


def test_empty_list_says_so(db, client):
    html = main_html(client.get(LIST_URL))

    assert "Aucune actualité pour le moment." in html


def test_trailing_slash_redirects_to_the_list(client):
    response = client.get("/actualites/")

    assert response.status_code == HTTPStatus.MOVED_PERMANENTLY
    assert response.url == LIST_URL


def test_card_shows_badge_title_and_summary(db, client):
    NewsDjangoFactory(
        slug="salon",
        content={"title": "Salon", "badge": "Événement", "summary": "Le 3 mars."},
    )

    html = main_html(client.get(LIST_URL))

    assert re.search(r'<h2 class="fr-card__title">\s*<a [^>]*>Salon</a>', html)
    assert '<p class="fr-card__desc">Le 3 mars.</p>' in html
    assert ">Événement</p>" in html
    assert "fr-pagination" not in html


def test_expired_news_is_neither_listed_nor_reachable(db, client):
    now = timezone.now()
    NewsDjangoFactory(slug="retiree", expires_at=now - timedelta(minutes=1))
    NewsDjangoFactory(slug="en-ligne", expires_at=now + timedelta(days=1))

    assert listed_slugs(client.get(LIST_URL)) == ["en-ligne"]
    assert client.get(detail_url("en-ligne")).status_code == HTTPStatus.OK
    assert client.get(detail_url("retiree")).status_code == HTTPStatus.NOT_FOUND


def test_other_content_types_are_neither_listed_nor_reachable(db, client):
    NewsDjangoFactory(slug="actualite")
    NewsDjangoFactory(slug="autre-type", content_type="other")

    assert listed_slugs(client.get(LIST_URL)) == ["actualite"]
    assert client.get(detail_url("actualite")).status_code == HTTPStatus.OK
    assert client.get(detail_url("autre-type")).status_code == HTTPStatus.NOT_FOUND


def test_unreadable_news_is_left_out_and_returns_404(db, client, editorial_logs):
    NewsDjangoFactory(slug="lisible")
    NewsDjangoFactory(slug="illisible", content={"version": 2})

    assert listed_slugs(client.get(LIST_URL)) == ["lisible"]
    assert client.get(detail_url("illisible")).status_code == HTTPStatus.NOT_FOUND
    assert editorial_levels(editorial_logs) == [logging.ERROR, logging.WARNING]


def test_unknown_news_returns_404(db, client):
    assert client.get(detail_url("inconnue")).status_code == HTTPStatus.NOT_FOUND


def test_shared_address_shows_the_latest_news(db, client):
    for age, title in ((1, "Ancienne"), (0, "Récente"), (2, "Très ancienne")):
        NewsDjangoFactory(
            slug="partagee",
            published_at=PUBLISHED_AT - timedelta(days=age),
            content={"title": title},
        )

    assert "<h1>Récente</h1>" in main_html(client.get(detail_url("partagee")))


def test_detail_shows_every_field_in_order(client, example_news):
    html = main_html(client.get(detail_url(COMPLETE)))

    article = unescape(html[html.index("<article") :])
    expected = [
        ">Événement</p>",
        "<h1>Mois de l'innovation publique en Normandie</h1>",
        ">Du 2 au 30 novembre 2026, les services de l'État en Normandie",
        '<time datetime="2026-11-02T09:00:00+01:00">2 novembre 2026</time>',
        "<h2>Au programme</h2>",
        "<p>Des <strong>ateliers</strong> et des visites à Rouen et à Caen.</p>",
        'href="https://www.example.com/programme">Consulter le programme</a>',
        'href="https://www.example.com/innovation"',
    ]
    positions = [article.find(part) for part in expected]
    assert -1 not in positions
    assert positions == sorted(positions)
    assert re.findall(r"<h\d", article) == ["<h1", "<h2"]


@pytest.mark.parametrize("url", [LIST_URL, detail_url(MINIMAL)], ids=["list", "detail"])
def test_missing_fields_leave_no_empty_tag(db, client, url):
    NewsDjangoFactory(slug=MINIMAL)

    html = main_html(client.get(url))

    assert empty_tags(html) == []
    assert "None" not in html
    assert "En savoir plus" not in html


def test_body_with_only_images_leaves_no_empty_tag(db, client, editorial_bucket):
    image = {"name": f"{'0' * 64}.jpg", "width": 800, "height": 600, "alt": None}
    NewsDjangoFactory(
        slug="image", content={"body": [{"type": "image", "image": image}]}
    )

    html = main_html(client.get(detail_url("image")))

    assert empty_tags(html) == []
    assert image["name"] in html
    assert "fr-btn" not in html


@pytest.mark.parametrize(
    ("url", "title", "description"),
    [
        (LIST_URL, "Actualités", LIST_DESCRIPTION),
        (
            f"{LIST_URL}?page=2",
            "Actualités (page 2 sur 2)",
            f"{LIST_DESCRIPTION} Liste, page 2 sur 2.",
        ),
        (
            detail_url("avec-chapo"),
            'Un salon "ouvert"',
            'Un chapô avec des "guillemets".',
        ),
        (
            detail_url("sans-chapo"),
            "Un guide",
            "Un guide, actualité publiée le 2 novembre 2026.",
        ),
    ],
    ids=["list", "second-page", "with-summary", "without-summary"],
)
def test_each_page_has_its_own_title_and_description(
    db, client, url, title, description
):
    create_thirteen_news()
    NewsDjangoFactory(
        slug="avec-chapo",
        content={
            "title": 'Un salon "ouvert"',
            "summary": 'Un chapô avec des "guillemets".',
        },
    )
    NewsDjangoFactory(slug="sans-chapo", content={"title": "Un guide"})

    assert head(client.get(url)) == [title, description, title, description]


def test_publication_date_is_in_paris_time(db, client):
    NewsDjangoFactory(
        slug="minuit", published_at=datetime(2026, 11, 2, 23, 30, tzinfo=UTC)
    )

    html = main_html(client.get(detail_url("minuit")))

    assert '<time datetime="2026-11-03T00:30:00+01:00">3 novembre 2026</time>' in html
