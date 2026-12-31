import re

import pytest
from django.urls import reverse
from pytest_django.asserts import assertContains, assertRedirects, assertTemplateUsed
from wagtail.models import Revision
from wagtail.test.utils.form_data import rich_text

from news.models import News
from tests.test_news import ADD_URL, image_value, news_form

PREVIEW_ON_ADD_URL = reverse("wagtailsnippets_news_news:preview_on_add")


def preview_article(client, form_data, url=PREVIEW_ON_ADD_URL):
    client.post(url, form_data)
    response = client.get(url)
    assertTemplateUsed(response, "news/preview.html")
    [article] = re.findall(r"<article.*</article>", response.content.decode(), re.S)
    return re.sub(r' data-block-key="[^"]*"', "", article)


def elements(article):
    return re.findall(r"<(?!/|div|article)([a-z0-9]+)", article)


def alt_texts(article):
    return re.findall(r'<img alt="([^"]*)"', article)


def test_complete_news_is_previewed_before_it_is_saved(admin_client, image):
    article = preview_article(
        admin_client,
        news_form(
            title="Été à Évry",
            badge="Événement",
            summary="Un chapô",
            external_url="https://example.com/evenement",
            main_image=[image_value(image, "Une façade")],
            body=[
                ("heading", "Au programme"),
                ("paragraph", rich_text("<p>Des <b>ateliers</b></p>")),
                ("image", image_value(image, "Un atelier")),
                ("link", {"label": "Voir", "url": "https://example.com/voir"}),
            ],
        ),
    )

    contents = [
        'alt="Une façade"',
        "Événement</p>",
        "<h1>Été à Évry</h1>",
        "Un chapô</p>",
        "<h2>Au programme</h2>",
        "<p>Des <b>ateliers</b></p>",
        'alt="Un atelier"',
        'href="https://example.com/voir">Voir</a>',
        'href="https://example.com/evenement"',
        "sur « Été à Évry »",
    ]
    positions = [article.find(content) for content in contents]
    assert -1 not in positions
    assert positions == sorted(positions)
    assert "Publiée le" not in article
    assert not News.objects.exists()


def test_published_news_is_previewed_as_typed_and_left_unchanged(admin_client):
    admin_client.post(ADD_URL, news_form(publish=True))
    news = News.objects.get()
    news.first_published_at = "2026-03-01T23:30:00Z"
    news.save()
    news.save_revision()
    url = reverse("wagtailsnippets_news_news:preview_on_edit", args=[news.pk])
    revisions = Revision.objects.count()

    article = preview_article(admin_client, news_form(title="Titre en cours"), url)

    assert "<h1>Titre en cours</h1>" in article
    assert "2 mars 2026</time>" in article
    assert News.objects.get().title == "Un titre"
    assert Revision.objects.count() == revisions


@pytest.mark.parametrize(
    "blocks",
    [
        {},
        {
            "main_image": [{"image": "", "alt_text": ""}],
            "body": [
                ("heading", ""),
                ("paragraph", rich_text("")),
                ("image", {"image": "", "alt_text": ""}),
                ("link", {"label": "Voir", "url": ""}),
                ("link", {"label": "", "url": "https://example.com/voir"}),
            ],
        },
    ],
    ids=["no-block", "empty-blocks"],
)
def test_empty_draft_has_a_preview_without_empty_element(admin_client, blocks):
    article = preview_article(admin_client, news_form(title="", slug="", **blocks))

    assert elements(article) == []
    assert "main-image" not in article
    assert "fr-content-media" not in article


@pytest.mark.parametrize("decorative", [True, False])
def test_image_without_alt_text_never_shows_its_file_name(
    admin_client, image, decorative
):
    value = image_value(image, decorative=decorative)

    article = preview_article(
        admin_client, news_form(main_image=[value], body=[("image", value)])
    )

    assert alt_texts(article) == ["", ""]


def test_deleted_image_leaves_no_trace(admin_client, image):
    value = image_value(image, "Une façade")
    form_data = news_form(main_image=[value], body=[("image", value)])
    image.delete()

    article = preview_article(admin_client, form_data)

    assert elements(article) == ["h1"]
    assert "main-image" not in article
    assert "fr-content-media" not in article


def test_external_link_does_not_quote_a_missing_title(admin_client):
    article = preview_article(
        admin_client,
        news_form(title="", slug="", external_url="https://example.com/evenement"),
    )

    assert elements(article) == ["p", "a", "span"]
    assert "«" not in article


def test_preview_requires_a_login(client, db):
    assertRedirects(
        client.get(PREVIEW_ON_ADD_URL),
        f"{reverse('wagtailadmin_login')}?next={PREVIEW_ON_ADD_URL}",
    )


def test_preview_opens_in_desktop_size(admin_client):
    html = admin_client.get(ADD_URL).content.decode()

    sizes = re.findall(r'<input[^>]*name="preview-size"[^>]*>', html)
    [checked] = [size for size in sizes if "checked" in size]
    assert 'value="desktop"' in checked


def test_checks_panel_can_inspect_the_preview(admin_client):
    admin_client.post(PREVIEW_ON_ADD_URL, news_form())

    assertContains(admin_client.get(PREVIEW_ON_ADD_URL), "<wagtail-userbar")
