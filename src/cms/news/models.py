import uuid
from typing import ClassVar

from django.db import models
from wagtail.admin.panels import FieldPanel, PublishingPanel, TitleFieldPanel
from wagtail.fields import StreamField
from wagtail.models import DraftStateMixin, RevisionMixin

from news.blocks import BodyBlock, ImageBlock, validate_web_url


class Region(models.TextChoices):
    ILE_DE_FRANCE = "11", "Île-de-France"
    CENTRE_VAL_DE_LOIRE = "24", "Centre-Val de Loire"
    BOURGOGNE_FRANCHE_COMTE = "27", "Bourgogne-Franche-Comté"
    NORMANDIE = "28", "Normandie"
    HAUTS_DE_FRANCE = "32", "Hauts-de-France"
    GRAND_EST = "44", "Grand Est"
    PAYS_DE_LA_LOIRE = "52", "Pays de la Loire"
    BRETAGNE = "53", "Bretagne"
    NOUVELLE_AQUITAINE = "75", "Nouvelle-Aquitaine"
    OCCITANIE = "76", "Occitanie"
    AUVERGNE_RHONE_ALPES = "84", "Auvergne-Rhône-Alpes"
    PROVENCE_ALPES_COTE_D_AZUR = "93", "Provence-Alpes-Côte d'Azur"
    CORSE = "94", "Corse"
    GUADELOUPE = "01", "Guadeloupe"
    MARTINIQUE = "02", "Martinique"
    GUYANE = "03", "Guyane"
    LA_REUNION = "04", "La Réunion"
    MAYOTTE = "06", "Mayotte"


class News(DraftStateMixin, RevisionMixin, models.Model):
    uuid = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    title = models.CharField("titre", max_length=255)
    slug = models.SlugField("adresse", max_length=255, unique=True)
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
        "région", max_length=2, choices=Region.choices, blank=True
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
        return self.title
