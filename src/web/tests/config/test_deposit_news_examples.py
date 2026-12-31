from application.editorial.services.news_copy import read_copy
from application.editorial.services.news_images import get_online_image
from application.editorial.services.read_editorial_content import (
    read_editorial_content,
)
from config.deposit_news_examples import deposit_news_examples
from infrastructure.django_apps.editorial.models import EditorialContentModel


def test_deposited_examples_are_readable(db, editorial_bucket):
    deposit_news_examples(editorial_bucket.s3, editorial_bucket.name)

    read_editorial_content()

    assert set(EditorialContentModel.objects.values_list("slug", flat=True)) == {
        "mois-de-l-innovation-publique-en-normandie",
        "ouverture-des-inscriptions",
        "decouvrir-les-metiers-du-numerique",
    }


def test_main_images_of_the_examples_are_deposited(db, editorial_bucket):
    deposit_news_examples(editorial_bucket.s3, editorial_bucket.name)

    read_editorial_content()

    examples = [read_copy(row) for row in EditorialContentModel.objects.all()]
    images = [
        get_online_image(news.id, item.name)
        for news in examples
        for item in (
            news.image,
            *(getattr(block, "image", None) for block in news.body),
        )
        if item
    ]
    assert len(images) == 3  # noqa: PLR2004
