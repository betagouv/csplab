import pytest
from django.core.files.base import ContentFile
from PIL import Image as PillowImage
from wagtail.images.models import Image


@pytest.fixture
def image(db):
    file = ContentFile(b"", name="IMG_1234.png")
    PillowImage.new("RGB", (8, 6)).save(file, "PNG")
    return Image.objects.create(title="IMG_1234", file=file)
