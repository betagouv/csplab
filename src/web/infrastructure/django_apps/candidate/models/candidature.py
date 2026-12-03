from collections.abc import Sequence
from uuid import UUID

from django.db import models

from domain.candidate.value_objects.statut_candidature import StatutCandidature
from domain.recruteur.value_objects.categorie_etapes_recrutement import (
    CategorieEtapeRecrutement,
)
from infrastructure.django_apps.recruteur.enums.motif_refus import MotifRefus
from infrastructure.django_apps.recruteur.models.etape import EtapeModel
from infrastructure.django_apps.tag.mixins import TaggedModelMixin, TaggedQuerySet
from infrastructure.django_apps.tag.models import CandidatureTagModel
from infrastructure.django_apps.users.fields import candidat_fk
from infrastructure.django_apps.utils.models import BaseDatedModel


class CandidatureQuerySet(TaggedQuerySet):
    def received(self) -> "CandidatureQuerySet":
        return self.exclude(statut=StatutCandidature.INITIAL.value)

    def withdrawn(self) -> "CandidatureQuerySet":
        return self.filter(statut=StatutCandidature.RETIREE.value)

    def to_process(self) -> "CandidatureQuerySet":
        return self.filter(
            statut=StatutCandidature.SOUMISE.value,
            etape__categorie=CategorieEtapeRecrutement.ENTREE.value,
        )

    def processed(self) -> "CandidatureQuerySet":
        return self.received().exclude(
            etape__categorie=CategorieEtapeRecrutement.ENTREE.value
        )

    def shortlisted(self) -> "CandidatureQuerySet":
        return self.received().filter(
            etape__categorie__in=[
                CategorieEtapeRecrutement.EN_COURS.value,
                CategorieEtapeRecrutement.ACCEPTE.value,
            ]
        )

    def refused(self) -> "CandidatureQuerySet":
        return self.received().filter(
            etape__categorie=CategorieEtapeRecrutement.REFUS.value
        )

    def selected(self) -> "CandidatureQuerySet":
        return self.received().filter(
            etape__categorie=CategorieEtapeRecrutement.ACCEPTE.value
        )

    def by_recrutement_and_candidature(
        self, recrutement_id, candidature_id
    ) -> "CandidatureQuerySet":
        return self.filter(etape__recrutement_id=recrutement_id, pk=candidature_id)

    def for_motif_refus_update(
        self, recrutement_id: UUID, candidature_id: UUID
    ) -> "CandidatureQuerySet":
        return (
            self.by_recrutement_and_candidature(recrutement_id, candidature_id)
            .select_related("etape")
            .select_for_update(of=("self",))
        )

    def by_recrutement(self, recrutement_id) -> "CandidatureQuerySet":
        return (
            self.filter(etape__recrutement_id=recrutement_id)
            .select_related("candidat__utilisateur", "etape")
            .order_by("etape__updated_at", "created_at")
        )

    def by_etape(self, etape_id) -> "CandidatureQuerySet":
        return self.filter(etape_id=etape_id).order_by("created_at")

    def for_etape_change(
        self, recrutement_id: UUID, candidature_ids: Sequence[UUID]
    ) -> "CandidatureQuerySet":
        return (
            self.filter(etape__recrutement_id=recrutement_id, id__in=candidature_ids)
            .order_by("pk")
            .select_for_update(of=("self",))
        )

    def with_detail(self) -> "CandidatureQuerySet":
        return self.select_related(
            "candidat__utilisateur", "etape__recrutement__offre"
        ).prefetch_related("etape__recrutement__etapes")


class CandidatureModel(TaggedModelMixin, BaseDatedModel):
    candidat = candidat_fk(related_name="candidatures")
    statut = models.CharField(
        max_length=20,
        choices=[(s.value, s.value) for s in StatutCandidature],
        default=StatutCandidature.INITIAL.value,
    )
    updated_by_candidate = models.DateTimeField(null=True, blank=True)
    updated_by_recruteur = models.DateTimeField(null=True, blank=True)
    documents = models.JSONField(null=True, blank=True)
    motif_refus = models.CharField(
        max_length=50,
        choices=MotifRefus.choices,
        null=True,
        blank=True,
    )
    etape = models.ForeignKey(
        EtapeModel,
        on_delete=models.PROTECT,
        db_column="etape_id",
        related_name="candidatures",
        help_text=(
            "Étape courante du recrutement (par défaut, l'étape ENTREE "
            "du recrutement correspondant à l'offre)."
        ),
    )

    objects = CandidatureQuerySet.as_manager()
    tags_liaison_model = CandidatureTagModel

    unread_conversations: int

    class Meta:
        db_table = "candidature"
        verbose_name = "Candidature"
        verbose_name_plural = "Candidatures"
        constraints = [
            models.UniqueConstraint(
                fields=["candidat_id", "etape_id"],
                name="unique_candidature_candidat_etape",
            )
        ]

    def __str__(self) -> str:
        return str(self.id)
