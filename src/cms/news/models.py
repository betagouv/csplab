import uuid
from typing import ClassVar

from django.db import models
from referentiel.value_objects.region import Region
from wagtail.admin.panels import FieldPanel, PublishingPanel, TitleFieldPanel
from wagtail.fields import StreamField
from wagtail.models import DraftStateMixin, PreviewableMixin, RevisionMixin

from news.blocks import BodyBlock, ImageBlock, validate_web_url


class News(PreviewableMixin, DraftStateMixin, RevisionMixin, models.Model):
    default_preview_size = "desktop"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    live = models.BooleanField("en ligne", default=False, editable=False)
    title = models.CharField("titre", max_length=255)
    slug = models.SlugField("adresse", max_length=255, unique=True, null=True)
    badge = models.CharField("badge", max_length=50, blank=True)
    summary = models.TextField("chapô", blank=True)
    image = StreamField(
        [("image", ImageBlock())],
        verbose_name="image principale",
        max_num=1,
        blank=True,
    )
    featured = models.BooleanField("à la une", default=False)
    body = StreamField(BodyBlock(), verbose_name="corps", blank=True)
    external_url = models.URLField(
        "lien externe", blank=True, validators=[validate_web_url]
    )
    region = models.CharField(
        "région", max_length=2, choices=list(Region.NAMES.items()), blank=True
    )

    panels: ClassVar[list] = [
        TitleFieldPanel("title"),
        FieldPanel("slug"),
        FieldPanel("badge"),
        FieldPanel("summary"),
        FieldPanel("image"),
        FieldPanel("featured"),
        FieldPanel("body"),
        FieldPanel("external_url"),
        FieldPanel("region"),
        PublishingPanel(),
    ]

    class Meta:
        verbose_name = "actualité"
        verbose_name_plural = "actualités"

    def __str__(self) -> str:
        return self.title or "Actualité sans titre"

    def get_preview_template(self, request, mode_name) -> str:
        return "news/preview.html"
