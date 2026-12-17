from pathlib import Path

from django.core.files.base import ContentFile
from wagtail.images.models import Image

IMAGES_DIR = Path(__file__).resolve().parent.parent / "static/candidate/images"
BANNER_IMAGE = "advice/Periode-dimmersion-professionnelle1-800x445.png"
IMAGE_BLOCK_IMAGE = "territory-normandie/Logo-4-800x450.jpg"
CARD_IMAGES = [
    "territories/normandie.png",
    "territories/bretagne.png",
    "territories/occitanie.png",
]


def demo_image(relative_path):
    title = f"Démo {relative_path}"
    existing = Image.objects.filter(title=title).first()
    if existing:
        return existing
    file = IMAGES_DIR / relative_path
    return Image.objects.create(
        title=title, file=ContentFile(file.read_bytes(), name=file.name)
    )


def _with_image(kind, value, cards):
    if kind == "banner":
        return {**value, "image": demo_image(BANNER_IMAGE)}
    if kind == "image":
        return {**value, "image": demo_image(IMAGE_BLOCK_IMAGE)}
    if kind == "cards":
        return {"cards": [{**card, "image": next(cards)} for card in value["cards"]]}
    return value


def with_demo_images(body):
    cards = iter(demo_image(path) for path in CARD_IMAGES)
    return [(kind, _with_image(kind, value, cards)) for kind, value in body]
