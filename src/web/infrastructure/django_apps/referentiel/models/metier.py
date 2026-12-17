from django.db import models
from django.db.models import OuterRef, Subquery
from referentiel.value_objects.job_family_referential import JobFamilyReferential

from infrastructure.django_apps.referentiel.models.emploi_reference import (
    EmploiReferenceModel,
)
from infrastructure.django_apps.utils.models import BaseDatedModel


class MetierQuerySet(models.QuerySet):
    def by_offer_family_code(self, offer_family_code: str) -> "MetierQuerySet":
        return self.filter(offer_family_code=offer_family_code)

    def active(self) -> "MetierQuerySet":
        return self.filter(archived_at__isnull=True)

    def by_functional_areas(self, codes: list[str] | None) -> "MetierQuerySet":
        return self.filter(domaine_fonctionnel_code__in=codes) if codes else self

    def by_offer_family_codes(self, codes: list[str] | None) -> "MetierQuerySet":
        return self.filter(offer_family_code__in=codes) if codes else self

    def by_active(self, active: bool | None) -> "MetierQuerySet":
        return self if active is None else self.filter(archived_at__isnull=active)

    def by_versant(self, versant: str | None) -> "MetierQuerySet":
        return self.filter(versants__contains=[versant]) if versant else self

    def functional_area_codes(self) -> set[str]:
        return set(self.values_list("domaine_fonctionnel_code", flat=True))

    def stable_order(self) -> "MetierQuerySet":
        return self.order_by("offer_family_code", "id")

    def without_emploi_reference(self) -> "MetierQuerySet":
        return self.filter(emploi_reference__isnull=True)

    def link_emplois_reference(self) -> int:
        emplois_reference = EmploiReferenceModel.objects.filter(
            code=OuterRef("offer_family_code"),
            job_family_referential=OuterRef("job_family_referential"),
        )
        return self.update(
            emploi_reference=Subquery(emplois_reference.values("id")[:1])
        )


class MetierModel(BaseDatedModel):
    external_id = models.CharField(max_length=8, unique=True)
    libelle_long = models.CharField(max_length=500)
    definition_synthetique = models.TextField(null=True, blank=True)
    domaine_fonctionnel_code = models.CharField(max_length=3)
    offer_family_code = models.CharField(max_length=8)
    emploi_reference = models.ForeignKey(
        EmploiReferenceModel,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="metiers",
    )
    job_family_referential = models.CharField(
        max_length=50,
        choices=JobFamilyReferential.choices,
        default=JobFamilyReferential.RMFPV2,
    )
    versants = models.JSONField(default=list, null=True, blank=True)
    conditions_particulieres = models.JSONField(default=list, null=True, blank=True)
    activites = models.JSONField(default=list)

    processing = models.BooleanField(default=False)
    processed_at = models.DateTimeField(null=True, blank=True)
    archived_at = models.DateTimeField(null=True, blank=True)

    objects = MetierQuerySet.as_manager()

    @property
    def is_active(self) -> bool:
        return self.archived_at is None

    class Meta:
        db_table = "metiers"
        verbose_name = "Métier"
        verbose_name_plural = "Métiers"
        indexes = [
            models.Index(fields=["external_id"]),
        ]
        constraints = [
            models.CheckConstraint(
                condition=~models.Q(offer_family_code=""),
                name="metiers_offer_family_code_not_empty",
            ),
        ]
