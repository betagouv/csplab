from io import BytesIO

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from PIL import Image as PillowImage
from wagtail.images.models import Image
from wagtail.models import Collection


def upload(client, name, image_format, padding=0):
    content = BytesIO()
    PillowImage.new("RGB", (8, 6)).save(content, image_format)
    return client.post(
        reverse("wagtailimages:add"),
        {
            "title": "Image",
            "file": SimpleUploadedFile(name, content.getvalue() + b"\0" * padding),
            "collection": Collection.get_first_root_node().pk,
        },
    )


@pytest.mark.parametrize(
    ("name", "image_format"),
    [("a.jpg", "JPEG"), ("a.jpeg", "JPEG"), ("a.png", "PNG"), ("a.webp", "WEBP")],
)
def test_accepted_image_is_saved(admin_client, name, image_format):
    upload(admin_client, name, image_format)

    assert Image.objects.exists()


def test_other_image_format_is_refused(admin_client):
    response = upload(admin_client, "a.gif", "GIF")

    assert response.context["form"].errors["file"] == [
        "Format d'image non supporté. Formats supportés : JPG, JPEG, PNG, WEBP."
    ]
    assert not Image.objects.exists()


def test_image_over_5_mb_is_refused(admin_client):
    response = upload(admin_client, "a.png", "PNG", padding=5 * 1024 * 1024)

    assert "Ce fichier est trop gros" in response.context["form"].errors["file"][0]
    assert not Image.objects.exists()
