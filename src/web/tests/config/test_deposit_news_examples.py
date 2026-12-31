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
