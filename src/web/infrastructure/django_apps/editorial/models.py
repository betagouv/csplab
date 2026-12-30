from datetime import datetime

from django.db import models

from infrastructure.django_apps.utils.models import BaseDatedModel


class NewsQuerySet(models.QuerySet):
    def online(self, now: datetime) -> "NewsQuerySet":
        return self.filter(
            models.Q(expires_at__isnull=True) | models.Q(expires_at__gt=now)
        )


class NewsModel(BaseDatedModel):
    digest = models.CharField(max_length=64)
    payload = models.BinaryField()
    slug = models.TextField()
    featured = models.BooleanField()
    published_at = models.DateTimeField()
    expires_at = models.DateTimeField(null=True, blank=True)

    objects = NewsQuerySet.as_manager()

    class Meta:
        db_table = "editorial_news"
        verbose_name = "Actualité"
        verbose_name_plural = "Actualités"

    def __str__(self) -> str:
        return self.slug
