import re
from datetime import timedelta
from http import HTTPStatus

import pytest
from django.core.files.base import ContentFile
from django.urls import reverse
from django.utils import timezone
from PIL import Image as PillowImage
from wagtail.images.models import Image
from wagtail.models import get_page_models
from wagtail.snippets.models import get_snippet_models
from wagtail.test.utils.form_data import nested_form_data, rich_text, streamfield

from news.models import News, Region

ADD_URL = reverse("wagtailsnippets_news_news:add")
ALT_TEXT_ERROR = (
    "Écrivez un texte alternatif ou cochez « image décorative », pas les deux."
)
LINK_ERROR = "Un lien doit mener à une adresse web ou à une adresse électronique."


@pytest.fixture
def image(db):
    file = ContentFile(b"", name="IMG_1234.png")
    PillowImage.new("RGB", (8, 6)).save(file, "PNG")
    return Image.objects.create(title="IMG_1234", file=file)


def news_form(publish=False, main_image=(), body=(), **fields):
    data = {
        "title": "Un titre",
        "slug": "un-titre",
        "badge": "",
        "summary": "",
        "external_url": "",
        "region": "",
        "go_live_at": "",
        "expire_at": "",
        "image": streamfield([("image", value) for value in main_image]),
        "body": streamfield(list(body)),
        **fields,
    }
    if publish:
        data["action-publish"] = "1"
    return nested_form_data(data)


def image_value(image, alt_text="", decorative=False):
    value = {"image": image.pk, "alt_text": alt_text}
    return {**value, "decorative": "on"} if decorative else value


def block_error(response, field, name=None):
    [error] = response.context["form"].errors[field].as_data()
    error = error.block_errors[0]
    return (error.block_errors[name] if name else error).messages


def paragraph_html(news):
    [paragraph] = [block for block in news.body if block.block_type == "paragraph"]
    return re.sub(r' data-block-key="[^"]*"', "", paragraph.value.source)


def test_complete_news_is_published_as_written(admin_client, image):
    expire_at = timezone.localtime() + timedelta(days=30)

    admin_client.post(
        ADD_URL,
        news_form(
            publish=True,
            title="Été à Évry",
            slug="ete-a-evry",
            badge="Événement",
            summary="Un chapô",
            featured="on",
            external_url="https://example.com/evenement",
            region=Region.NORMANDIE,
            expire_at=expire_at.strftime("%Y-%m-%d %H:%M"),
            main_image=[image_value(image, "Une façade")],
            body=[
                ("heading", "Au programme"),
                ("paragraph", rich_text("<p>Des <b>ateliers</b></p>")),
                ("image", image_value(image, "Un atelier")),
                ("link", {"label": "Voir", "url": "https://example.com/voir"}),
            ],
        ),
    )

    news = News.objects.get()
    assert news.live
    assert news.first_published_at
    assert news.expire_at == expire_at.replace(second=0, microsecond=0)
    assert (news.title, news.slug) == ("Été à Évry", "ete-a-evry")
    assert (news.badge, news.summary) == ("Événement", "Un chapô")
    assert news.featured
    assert news.external_url == "https://example.com/evenement"
    assert news.region == Region.NORMANDIE
    assert dict(news.image[0].value) == {
        "image": image,
        "alt_text": "Une façade",
        "decorative": False,
    }
    assert [block.block_type for block in news.body] == [
        "heading",
        "paragraph",
        "image",
        "link",
    ]
    assert news.body[0].value == "Au programme"
    assert paragraph_html(news) == "<p>Des <b>ateliers</b></p>"
    assert news.body[2].value["alt_text"] == "Un atelier"
    assert dict(news.body[3].value) == {
        "label": "Voir",
        "url": "https://example.com/voir",
    }


def test_incomplete_draft_is_saved(admin_client, image):
    admin_client.post(
        ADD_URL,
        news_form(
            title="",
            main_image=[image_value(image)],
            body=[
                ("heading", ""),
                ("paragraph", rich_text("")),
                ("image", {"image": "", "alt_text": ""}),
                ("link", {"label": "", "url": ""}),
            ],
        ),
    )

    assert not News.objects.get().live


@pytest.mark.parametrize("alt_text", ["", "   "])
def test_body_image_without_alt_text_is_not_published(admin_client, image, alt_text):
    response = admin_client.post(
        ADD_URL,
        news_form(publish=True, body=[("image", image_value(image, alt_text))]),
    )

    assert block_error(response, "body", "alt_text") == [ALT_TEXT_ERROR]
    assert not News.objects.exists()


def test_main_image_without_alt_text_is_not_published(admin_client, image):
    response = admin_client.post(
        ADD_URL, news_form(publish=True, main_image=[image_value(image)])
    )

    assert block_error(response, "image", "alt_text") == [ALT_TEXT_ERROR]
    assert not News.objects.exists()


def test_decorative_image_is_published(admin_client, image):
    admin_client.post(
        ADD_URL,
        news_form(publish=True, body=[("image", image_value(image, decorative=True))]),
    )

    news = News.objects.get()
    assert news.live
    assert news.body[0].value["decorative"]


def test_image_with_alt_text_and_decorative_is_not_published(admin_client, image):
    response = admin_client.post(
        ADD_URL,
        news_form(
            publish=True, body=[("image", image_value(image, "Une façade", True))]
        ),
    )

    assert block_error(response, "body", "alt_text") == [ALT_TEXT_ERROR]
    assert not News.objects.exists()


def test_second_main_image_is_refused(admin_client, image):
    response = admin_client.post(
        ADD_URL, news_form(main_image=[image_value(image), image_value(image)])
    )

    assert "image" in response.context["form"].errors
    assert not News.objects.exists()


def test_incomplete_news_cannot_be_scheduled(admin_client, image):
    go_live_at = timezone.localtime() + timedelta(days=1)

    response = admin_client.post(
        ADD_URL,
        news_form(
            publish=True,
            go_live_at=go_live_at.strftime("%Y-%m-%d %H:%M"),
            body=[("image", image_value(image))],
        ),
    )

    assert block_error(response, "body", "alt_text") == [ALT_TEXT_ERROR]
    assert not News.objects.exists()


def test_slug_with_accent_is_refused(admin_client):
    response = admin_client.post(ADD_URL, news_form(slug="été"))

    assert "slug" in response.context["form"].errors
    assert not News.objects.exists()


def test_paragraph_keeps_only_accepted_formatting(admin_client):
    written = (
        "<p><b>gras</b> <i>italique</i> x<sup>2</sup> <s>barré</s> "
        "H<sub>2</sub>O <code>code</code></p>"
        "<ul><li>puce</li></ul><ol><li>numéro</li></ol>"
    )
    features = [
        "bold",
        "italic",
        "superscript",
        "strikethrough",
        "subscript",
        "code",
        "ul",
        "ol",
    ]

    admin_client.post(
        ADD_URL, news_form(body=[("paragraph", rich_text(written, features=features))])
    )

    assert paragraph_html(News.objects.get()) == (
        "<p><b>gras</b> <i>italique</i> x<sup>2</sup> barré H2O code</p>"
        "<ul><li>puce</li></ul><ol><li>numéro</li></ol>"
    )


@pytest.mark.parametrize("href", ["https://example.com", "mailto:a@example.com"])
def test_web_and_email_links_are_accepted_in_paragraphs(admin_client, href):
    html = f'<p><a href="{href}">lien</a></p>'

    admin_client.post(ADD_URL, news_form(body=[("paragraph", rich_text(html))]))

    assert paragraph_html(News.objects.get()) == html


@pytest.mark.parametrize(
    "attributes",
    [
        'href="tel:0102030405"',
        'href="#ancre"',
        'href="ftp://example.com"',
        'linktype="page" id="1"',
    ],
)
def test_other_links_are_refused_in_paragraphs(admin_client, attributes):
    html = f"<p><a {attributes}>lien</a></p>"

    response = admin_client.post(
        ADD_URL, news_form(body=[("paragraph", rich_text(html))])
    )

    assert block_error(response, "body") == [LINK_ERROR]
    assert not News.objects.exists()


@pytest.mark.parametrize(
    ("field", "fields"),
    [
        ("external_url", {"external_url": "ftp://example.com"}),
        ("body", {"body": [("link", {"label": "x", "url": "ftp://example.com"})]}),
    ],
)
def test_only_web_addresses_are_accepted(admin_client, field, fields):
    response = admin_client.post(ADD_URL, news_form(**fields))

    assert field in response.context["form"].errors
    assert not News.objects.exists()


def test_uuid_is_kept_when_published_again(admin_client):
    admin_client.post(ADD_URL, news_form(publish=True))
    news = News.objects.get()
    admin_client.post(reverse("wagtailsnippets_news_news:unpublish", args=[news.pk]))
    assert not News.objects.get().live

    admin_client.post(
        reverse("wagtailsnippets_news_news:edit", args=[news.pk]),
        news_form(publish=True, title="Autre titre", slug="autre-titre"),
    )

    published = News.objects.get()
    assert published.live
    assert published.slug == "autre-titre"
    assert published.uuid == news.uuid


def test_copy_has_its_own_uuid(admin_client):
    admin_client.post(ADD_URL, news_form(publish=True))
    news = News.objects.get()
    copy_page = admin_client.get(
        reverse("wagtailsnippets_news_news:copy", args=[news.pk])
    )

    admin_client.post(copy_page.context["action_url"], news_form(slug="copie"))

    assert News.objects.get(slug="un-titre").uuid == news.uuid
    assert News.objects.get(slug="copie").uuid != news.uuid


def test_slug_follows_the_title_of_a_new_news(admin_client):
    response = admin_client.get(ADD_URL)

    assert response.status_code == HTTPStatus.OK
    assert "keyup-&gt;w-sync#apply" in response.content.decode()


def test_news_is_the_only_content_type_to_create():
    assert get_snippet_models() == [News]
    assert not [model for model in get_page_models() if model.is_creatable]
