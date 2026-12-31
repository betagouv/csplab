import logging
from typing import Any

from django.apps import AppConfig
from django.db import connection, transaction
from django.db.models.signals import post_delete
from wagtail.signals import published, unpublished

logger = logging.getLogger(__name__)


def _export() -> None:
    from news.export import export_news  # noqa: PLC0415

    try:
        export_news()
    except Exception:
        logger.exception("News export failed")


def export_on_commit(sender: Any, **kwargs: Any) -> None:
    # A bulk deletion sends one signal per news: export them all at once
    if not any(callback is _export for _, callback, _ in connection.run_on_commit):
        transaction.on_commit(_export)


class NewsConfig(AppConfig):
    name = "news"

    def ready(self) -> None:
        for signal in (published, unpublished, post_delete):
            signal.connect(export_on_commit, sender=self.get_model("News"))
