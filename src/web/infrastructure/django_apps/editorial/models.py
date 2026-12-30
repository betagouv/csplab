from datetime import datetime

from django.db import models
from referentiel.entities.news import News

from infrastructure.django_apps.utils.models import BaseDatedModel


class EditorialContentType(models.TextChoices):
    folder: str
    contract: type[News]

    def __new__(cls, value: str, folder: str, contract: type[News]):
        member = str.__new__(cls, value)
        member._value_ = value
        member.folder = folder
        member.contract = contract
        return member

    NEWS = "news", "news", News, "Actualité"


class EditorialContentQuerySet(models.QuerySet):
    def of_type(self, content_type: EditorialContentType) -> "EditorialContentQuerySet":
        return self.filter(content_type=content_type)

    def online(self, now: datetime) -> "EditorialContentQuerySet":
        return self.filter(
            models.Q(expires_at__isnull=True) | models.Q(expires_at__gt=now)
        )

    def latest_first(self) -> "EditorialContentQuerySet":
        return self.order_by("-published_at", "-id")


class EditorialContentModel(BaseDatedModel):
    content_type = models.CharField(
        max_length=20, choices=EditorialContentType.choices, db_index=True
    )
    digest = models.CharField(max_length=64)
    payload = models.BinaryField()
    slug = models.TextField()
    published_at = models.DateTimeField()
    expires_at = models.DateTimeField(null=True, blank=True)

    objects = EditorialContentQuerySet.as_manager()

    class Meta:
        db_table = "editorial_content"
        verbose_name = "Contenu éditorial"
        verbose_name_plural = "Contenus éditoriaux"

    def __str__(self) -> str:
        return self.slug
