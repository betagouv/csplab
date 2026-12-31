import re
from datetime import timedelta
from http import HTTPStatus
from uuid import uuid4

import pytest
from django.urls import reverse
from django.utils import timezone

from infrastructure.factories.editorial.news_django_factory import NewsDjangoFactory
from tests.utils.editorial_images import image, image_block

LIST_URL = "/actualites"
DETAIL_URL = "/actualites/salon"
MEBIBYTE = 1024 * 1024
MAIN, BODY = f"{'a' * 64}.webp", f"{'b' * 64}.jpg"


def image_url(news_id, name: str) -> str:
    return reverse("editorial:news_image", args=[news_id, name])


def image_tags(response) -> list[str]:
    assert response.status_code == HTTPStatus.OK
    main = re.search(r"<main.*</main>", response.content.decode(), re.S)
    assert main
    return re.findall(r"<img[^>]*>", main[0])


@pytest.fixture
def illustrated_news(db):
    return NewsDjangoFactory(
        slug="salon",
        content={
            "image": image(MAIN, alt='Un salon "ouvert"'),
            "body": [
                {"type": "heading", "text": "Avant"},
                image_block(BODY, alt=None),
                {"type": "heading", "text": "Après"},
            ],
        },
    )


@pytest.mark.parametrize(
    ("extension", "content_type"),
    [("jpg", "image/jpeg"), ("png", "image/png"), ("webp", "image/webp")],
)
def test_cited_image_is_served_with_its_own_type(
    db, client, editorial_bucket, extension, content_type
):
    main = editorial_bucket.put_image(b"main", extension)
    body = editorial_bucket.put_image(b"body", extension)
    news = NewsDjangoFactory(
        content={"image": image(main), "body": [image_block(body)]}
    )

    for name, content in ((main, b"main"), (body, b"body")):
        response = client.get(image_url(news.id, name))

        assert response.status_code == HTTPStatus.OK
        assert response.content == content
        assert response["Content-Type"] == content_type
        assert response["X-Content-Type-Options"] == "nosniff"
        assert response["Cache-Control"] == "private, max-age=31536000, immutable"


@pytest.mark.parametrize(
    "case",
    ["uncited", "other-news", "expired", "unknown-news", "absent", "too-big", "outage"],
)
def test_other_images_return_404_and_are_not_cached(
    db, client, editorial_bucket, editorial_logs, case
):
    content = b"x" * (MEBIBYTE + 1) if case == "too-big" else b"image"
    name = editorial_bucket.put_image(content)
    expires_at = timezone.now() - timedelta(minutes=1) if case == "expired" else None
    news = NewsDjangoFactory(content={"image": image(name)}, expires_at=expires_at)
    news_id = news.id
    if case == "uncited":
        name = editorial_bucket.put_image(b"uncited")
    elif case == "other-news":
        news_id = NewsDjangoFactory().id
    elif case == "unknown-news":
        news_id = uuid4()
    elif case == "absent":
        editorial_bucket.delete_file(f"images/{name}")
    elif case == "outage":
        editorial_bucket.fail(f"images/{name}")

    response = client.get(image_url(news_id, name))

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response["Cache-Control"] == "no-store"
    is_read = case in ("absent", "too-big", "outage")
    assert editorial_bucket.requests == ([f"images/{name}"] if is_read else [])


def test_card_shows_the_main_image(client, editorial_bucket, illustrated_news):
    [tag] = image_tags(client.get(LIST_URL))

    assert f'src="{image_url(illustrated_news.id, MAIN)}"' in tag
    assert 'width="800"' in tag
    assert 'height="450"' in tag
    assert 'alt="Un salon &quot;ouvert&quot;"' in tag


def test_detail_shows_the_main_image_then_those_of_the_body(
    client, editorial_bucket, illustrated_news
):
    response = client.get(DETAIL_URL)

    main, body = image_tags(response)
    assert f'src="{image_url(illustrated_news.id, MAIN)}"' in main
    assert 'alt="Un salon &quot;ouvert&quot;"' in main
    assert "lazy" not in main
    assert f'src="{image_url(illustrated_news.id, BODY)}"' in body
    assert 'width="800"' in body
    assert 'height="450"' in body
    assert 'alt=""' in body
    assert 'loading="lazy"' in body
    html = response.content.decode()
    parts = [main, "<h1>", "<h2>Avant</h2>", body, "<h2>Après</h2>"]
    positions = [html.index(part) for part in parts]
    assert positions == sorted(positions)


def test_only_the_first_row_of_cards_loads_at_once(db, client, editorial_bucket):
    NewsDjangoFactory.create_batch(5, content={"image": image(MAIN)})

    tags = image_tags(client.get(LIST_URL))

    assert ["lazy" in tag for tag in tags] == [False, False, False, True, True]


@pytest.mark.parametrize("url", [LIST_URL, DETAIL_URL], ids=["list", "detail"])
def test_pages_never_call_the_storage(client, editorial_bucket, illustrated_news, url):
    assert image_tags(client.get(url))
    assert editorial_bucket.requests == []


@pytest.mark.parametrize("url", [LIST_URL, DETAIL_URL], ids=["list", "detail"])
@pytest.mark.parametrize("case", ["outage", "no-redis", "not-configured"])
def test_text_is_shown_without_images(
    client, settings, editorial_bucket, editorial_logs, illustrated_news, url, case
):
    if case == "outage":
        editorial_bucket.fail(f"images/{MAIN}")
        client.get(image_url(illustrated_news.id, MAIN))
    elif case == "no-redis":
        unreachable = {**settings.CACHES["default"], "LOCATION": "redis://localhost:1"}
        settings.CACHES = {"default": unreachable}
    else:
        settings.STORAGES = {
            alias: options
            for alias, options in settings.STORAGES.items()
            if not alias.startswith("editorial")
        }

    response = client.get(url)

    assert image_tags(response) == []
    html = response.content.decode()
    assert "data-news-image" not in html
    assert "Titre de salon" in html
