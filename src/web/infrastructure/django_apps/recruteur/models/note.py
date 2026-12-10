from django.db import models

from domain.recruteur.value_objects.roles import AgentOrganismeRole
from infrastructure.django_apps.candidate.models.candidature import CandidatureModel
from infrastructure.django_apps.recruteur.models.recrutement import (
    recrutement_role_of,
)
from infrastructure.django_apps.tag.mixins import TaggedModelMixin, TaggedQuerySet
from infrastructure.django_apps.users.fields import agent_fk
from infrastructure.django_apps.utils.models import BaseDatedModel


class NoteQuerySet(TaggedQuerySet):
    def active(self) -> "NoteQuerySet":
        return self.filter(supprimee_le__isnull=True)

    def for_team(self) -> "NoteQuerySet":
        return self.active().filter(est_privee=False)

    def personal(self) -> "NoteQuerySet":
        return self.active().filter(est_privee=True)

    def by_candidature(self, candidature_id) -> "NoteQuerySet":
        return (
            self.select_related("publie_par__utilisateur")
            .active()
            .filter(candidature_id=candidature_id)
            .order_by("-created_at")
        )

    def visibles_par(self, agent_id) -> "NoteQuerySet":
        return self.filter(
            models.Q(est_privee=False) | models.Q(publie_par_id=agent_id)
        )

    def with_organisme_role(self, role: AgentOrganismeRole) -> "NoteQuerySet":
        return self.annotate(organisme_role=models.Value(role.value))

    def with_recrutement_role(self, recrutement_id, agent_id) -> "NoteQuerySet":
        return self.annotate(
            recrutement_role=recrutement_role_of(recrutement_id, agent_id)
        )

    def by_candidature_and_author(self, candidature_id, agent_id) -> "NoteQuerySet":
        return self.by_candidature(candidature_id).filter(publie_par_id=agent_id)

    def by_candidature_author_and_id(
        self, candidature_id, agent_id, note_id
    ) -> "NoteQuerySet":
        return self.by_candidature_and_author(candidature_id, agent_id).filter(
            pk=note_id
        )


class NoteModel(TaggedModelMixin, BaseDatedModel):
    candidature = models.ForeignKey(
        CandidatureModel,
        on_delete=models.PROTECT,
        db_column="candidature_id",
        related_name="notes",
    )
    message = models.TextField()
    publie_par = agent_fk(related_name="notes_publiees")
    supprimee_le = models.DateTimeField(null=True, blank=True)
    est_privee = models.BooleanField(default=False)

    objects = NoteQuerySet.as_manager()

    class Meta:
        db_table = "note"
        verbose_name = "Note"
        verbose_name_plural = "Notes"

    def __str__(self) -> str:
        return str(self.id)
