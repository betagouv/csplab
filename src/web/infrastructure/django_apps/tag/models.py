from collections.abc import Sequence
from uuid import UUID, uuid4

from django.db import IntegrityError, models
from django.db.models import Case, Count, OuterRef, Subquery, Value, When
from django.db.models.functions import Coalesce, Lower, Trim

from domain.recruteur.errors.tag_errors import (
    TagAlreadyOnCandidature,
    TagAlreadyOnMember,
    TagAlreadyOnNote,
    TagCategoryMismatch,
    TagOrganismeMismatch,
)
from infrastructure.django_apps.candidate.models.candidature import CandidatureModel
from infrastructure.django_apps.recruteur.models.note import NoteModel
from infrastructure.django_apps.recruteur.models.organisme import OrganismeModel
from infrastructure.django_apps.recruteur.models.recrutement import (
    RecrutementAgentModel,
)
from infrastructure.django_apps.utils.models import BaseDatedModel


class TagCategory(models.TextChoices):
    CANDIDATURE = "candidature", "Candidature"
    RECRUTEMENT_AGENT = "recrutement_agent", "Membre recrutement"
    NOTE = "note", "Note"


class TagColor(models.TextChoices):
    VERT = "vert", "Vert"
    MENTHE = "menthe", "Menthe"
    BLEU = "bleu", "Bleu"
    VIOLET = "violet", "Violet"
    ROSE = "rose", "Rose"
    ROUGE = "rouge", "Rouge"
    ORANGE = "orange", "Orange"
    BEIGE = "beige", "Beige"
    JAUNE = "jaune", "Jaune"
    GRIS = "gris", "Gris"


class TagQuerySet(models.QuerySet):
    def created_before(self, moment) -> "TagQuerySet":
        return self.filter(created_at__lt=moment)

    def never_used(self) -> "TagQuerySet":
        return self.filter(
            candidatures_liaisons__isnull=True,
            notes_liaisons__isnull=True,
            recrutement_agents_liaisons__isnull=True,
        )

    def by_organisme(self, organisme_id) -> "TagQuerySet":
        return self.filter(organisme_id=organisme_id)

    def by_id(self, organisme_id, tag_id) -> "TagQuerySet":
        return self.by_organisme(organisme_id).filter(pk=tag_id)

    def alphabetical(self, organisme_id) -> "TagQuerySet":
        return self.by_organisme(organisme_id).order_by(Lower("name"), "category")

    def by_category(self, organisme_id, category: TagCategory) -> "TagQuerySet":
        return self.alphabetical(organisme_id).filter(category=category)

    def with_usage_count(self) -> "TagQuerySet":
        return self.annotate(
            usage_count=Case(
                When(
                    category=TagCategory.CANDIDATURE,
                    then=_count_by_tag(CandidatureTagModel.objects.all()),
                ),
                When(
                    category=TagCategory.RECRUTEMENT_AGENT,
                    then=_count_by_tag(
                        RecrutementAgentTagModel.objects.on_active_members()
                    ),
                ),
                When(
                    category=TagCategory.NOTE,
                    then=_count_by_tag(NoteTagModel.objects.on_active_notes()),
                ),
                default=Value(0),
                output_field=models.IntegerField(),
            )
        )


def _count_by_tag(liaisons: models.QuerySet) -> Coalesce:
    return Coalesce(
        Subquery(
            liaisons.filter(tag=OuterRef("pk"))
            .order_by()
            .values("tag")
            .annotate(count=Count("pk"))
            .values("count")
        ),
        0,
    )


class TagModel(BaseDatedModel):
    organisme = models.ForeignKey(
        OrganismeModel,
        on_delete=models.CASCADE,
        db_column="organisme_id",
        related_name="tags",
    )
    name = models.CharField(max_length=25)
    category = models.CharField(max_length=20, choices=TagCategory.choices)
    color = models.CharField(
        max_length=20, choices=TagColor.choices, default=TagColor.BLEU
    )

    objects = TagQuerySet.as_manager()

    class Meta:
        db_table = "tag"
        verbose_name = "Étiquette"
        verbose_name_plural = "Étiquettes"
        constraints = [
            models.UniqueConstraint(
                Lower("name"),
                "organisme",
                "category",
                name="tag_unique_name_per_organisme_category",
            ),
            # TODO : renommer (couvre aussi les noms non trimés), lors d'une
            # prochaine migration
            models.CheckConstraint(
                condition=models.Q(name=Trim("name")) & ~models.Q(name=""),
                name="tag_name_non_vide",
            ),
        ]

    def __str__(self) -> str:
        return self.name


class CandidatureTagQuerySet(models.QuerySet):
    def by_tag(self, tag_id: UUID) -> "CandidatureTagQuerySet":
        return self.filter(tag_id=tag_id)

    def by_candidature_and_tag(
        self, candidature_id: UUID, tag_id: UUID
    ) -> "CandidatureTagQuerySet":
        return self.filter(candidature_id=candidature_id, tag_id=tag_id)

    def poser(self, *, candidature_id: UUID, tag: TagModel) -> "CandidatureTagModel":
        if tag.category != TagCategory.CANDIDATURE:
            raise TagCategoryMismatch(tag.pk, "candidature")
        candidature_dans_organisme = CandidatureModel.objects.filter(
            pk=candidature_id,
            etape__recrutement__organisme_id=tag.organisme_id,
        ).exists()
        if not candidature_dans_organisme:
            raise TagOrganismeMismatch(tag.pk, "candidature")
        # TODO : candidature supprimée après l'exists() : FK différée, 500 au commit
        try:
            return self.create(id=uuid4(), candidature_id=candidature_id, tag=tag)
        except IntegrityError as error:
            raise TagAlreadyOnCandidature(tag.pk) from error


class CandidatureTagModel(BaseDatedModel):
    tag = models.ForeignKey(
        TagModel, on_delete=models.CASCADE, related_name="candidatures_liaisons"
    )
    candidature = models.ForeignKey(
        CandidatureModel,
        on_delete=models.CASCADE,
        db_column="candidature_id",
        related_name="tags_liaisons",
    )

    objects = CandidatureTagQuerySet.as_manager()

    class Meta:
        db_table = "candidature_tag"
        verbose_name = "Étiquette de candidature"
        verbose_name_plural = "Étiquettes de candidature"
        constraints = [
            models.UniqueConstraint(
                fields=["tag", "candidature"], name="candidature_tag_unique"
            )
        ]

    def __str__(self) -> str:
        return f"{self.candidature_id} - {self.tag_id}"


class RecrutementAgentTagQuerySet(models.QuerySet):
    def by_tag(self, tag_id: UUID) -> "RecrutementAgentTagQuerySet":
        return self.filter(tag_id=tag_id)

    def on_active_members(self) -> "RecrutementAgentTagQuerySet":
        return self.filter(recrutement_agent__date_revocation__isnull=True)

    def by_members(
        self, recrutement_agent_ids: Sequence[UUID]
    ) -> "RecrutementAgentTagQuerySet":
        return self.filter(recrutement_agent_id__in=recrutement_agent_ids)

    def by_agent_and_tag(
        self, recrutement_agent_id: UUID, tag_id: UUID
    ) -> "RecrutementAgentTagQuerySet":
        return self.filter(recrutement_agent_id=recrutement_agent_id, tag_id=tag_id)

    def poser(
        self, *, recrutement_agent: RecrutementAgentModel, tag: TagModel
    ) -> "RecrutementAgentTagModel":
        if tag.category != TagCategory.RECRUTEMENT_AGENT:
            raise TagCategoryMismatch(tag.pk, "membre")
        membre_dans_organisme = RecrutementAgentModel.objects.filter(
            pk=recrutement_agent.pk,
            recrutement__organisme_id=tag.organisme_id,
        ).exists()
        if not membre_dans_organisme:
            raise TagOrganismeMismatch(tag.pk, "personne membre")
        try:
            return self.create(id=uuid4(), recrutement_agent=recrutement_agent, tag=tag)
        except IntegrityError as error:
            raise TagAlreadyOnMember(tag.pk) from error


class RecrutementAgentTagModel(BaseDatedModel):
    tag = models.ForeignKey(
        TagModel, on_delete=models.CASCADE, related_name="recrutement_agents_liaisons"
    )
    recrutement_agent = models.ForeignKey(
        RecrutementAgentModel,
        on_delete=models.CASCADE,
        db_column="recrutement_agent_id",
        related_name="tags_liaisons",
    )

    objects = RecrutementAgentTagQuerySet.as_manager()

    class Meta:
        db_table = "recrutement_agent_tag"
        verbose_name = "Étiquette de membre recrutement"
        verbose_name_plural = "Étiquettes de membre recrutement"
        constraints = [
            models.UniqueConstraint(
                fields=["recrutement_agent"], name="recrutement_agent_tag_unique"
            )
        ]

    def __str__(self) -> str:
        return f"{self.recrutement_agent_id} - {self.tag_id}"


class NoteTagQuerySet(models.QuerySet):
    def by_tag(self, tag_id: UUID) -> "NoteTagQuerySet":
        return self.filter(tag_id=tag_id)

    def on_active_notes(self) -> "NoteTagQuerySet":
        return self.filter(note__supprimee_le__isnull=True)

    def by_note_and_tag(self, note_id, tag_id) -> "NoteTagQuerySet":
        return self.filter(note_id=note_id, tag_id=tag_id)

    def poser(self, *, note: NoteModel, tag: TagModel) -> "NoteTagModel":
        if tag.category != TagCategory.NOTE:
            raise TagCategoryMismatch(tag.pk, "note")
        note_dans_organisme = NoteModel.objects.filter(
            pk=note.pk,
            candidature__etape__recrutement__organisme_id=tag.organisme_id,
        ).exists()
        if not note_dans_organisme:
            raise TagOrganismeMismatch(tag.pk, "note")
        # TODO : note supprimée hors verrou de l'appelant : FK différée, 500 au commit
        try:
            return self.create(id=uuid4(), note=note, tag=tag)
        except IntegrityError as error:
            raise TagAlreadyOnNote(tag.pk) from error


class NoteTagModel(BaseDatedModel):
    tag = models.ForeignKey(
        TagModel, on_delete=models.CASCADE, related_name="notes_liaisons"
    )
    note = models.ForeignKey(
        NoteModel,
        on_delete=models.CASCADE,
        db_column="note_id",
        related_name="tags_liaisons",
    )

    objects = NoteTagQuerySet.as_manager()

    class Meta:
        db_table = "note_tag"
        verbose_name = "Étiquette de note"
        verbose_name_plural = "Étiquettes de note"
        constraints = [
            models.UniqueConstraint(fields=["tag", "note"], name="note_tag_unique")
        ]

    def __str__(self) -> str:
        return f"{self.note_id} - {self.tag_id}"
