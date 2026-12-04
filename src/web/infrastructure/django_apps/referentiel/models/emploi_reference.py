from django.db import models
from referentiel.value_objects.job_family_referential import JobFamilyReferential

from infrastructure.django_apps.utils.models import BaseDatedModel


class EmploiReferenceQuerySet(models.QuerySet):
    def by_referential(self, referential: str) -> "EmploiReferenceQuerySet":
        return self.filter(job_family_referential=referential)

    def active(self) -> "EmploiReferenceQuerySet":
        return self.filter(archived_at__isnull=True)

    def excluding_codes(self, codes: list[str]) -> "EmploiReferenceQuerySet":
        return self.exclude(code__in=codes)


class EmploiReferenceModel(BaseDatedModel):
    code = models.CharField(max_length=8)
    label = models.CharField(max_length=500)
    functional_area_code = models.CharField(max_length=3)
    job_family_referential = models.CharField(
        max_length=50,
        choices=JobFamilyReferential.choices,
        default=JobFamilyReferential.RMFPV2,
    )
    archived_at = models.DateTimeField(null=True, blank=True)

    objects = EmploiReferenceQuerySet.as_manager()

    def __str__(self) -> str:
        return f"{self.code} - {self.label}"

    class Meta:
        db_table = "emplois_reference"
        verbose_name = "Emploi de référence"
        verbose_name_plural = "Emplois de référence"
        constraints = [
            models.UniqueConstraint(
                fields=["job_family_referential", "code"],
                name="emplois_reference_referential_code_unique",
            ),
            models.CheckConstraint(
                condition=~models.Q(code=""),
                name="emplois_reference_code_not_empty",
            ),
        ]
