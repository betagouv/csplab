from referentiel.entities.news import News

from application.editorial.errors.application_errors_editorial import NewsNotFound
from application.editorial.services.list_online_news import list_online_news
from application.editorial.services.news_copy import read_copy


def get_online_news(slug: str) -> News:
    latest = list_online_news().filter(slug=slug).first()
    news = read_copy(latest) if latest else None
    if news is None:
        raise NewsNotFound(slug)
    return news
