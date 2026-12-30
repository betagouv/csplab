from referentiel.entities.news import News

from application.editorial.services.refusals import (
    REFUSALS,
    refusal_reason,
    report_refusal,
)
from infrastructure.django_apps.editorial.models import EditorialContentModel


def read_copy(news: EditorialContentModel) -> News | None:
    try:
        return News.model_validate_json(bytes(news.payload))
    except REFUSALS as error:
        report_refusal(
            f"copy:{news.id}:{news.digest}",
            "Copy of news %s unreadable: %s",
            news.id,
            refusal_reason(error),
        )
        return None
