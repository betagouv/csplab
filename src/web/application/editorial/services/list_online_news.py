from django.utils import timezone

from infrastructure.django_apps.editorial.models import (
    EditorialContentModel,
    EditorialContentQuerySet,
    EditorialContentType,
)


def list_online_news() -> EditorialContentQuerySet:
    return (
        EditorialContentModel.objects.of_type(EditorialContentType.NEWS)
        .online(timezone.now())
        .latest_first()
    )
