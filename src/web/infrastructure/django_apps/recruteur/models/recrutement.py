from uuid import UUID

from django.db import models
from django.db.models import (
    BooleanField,
    Case,
    Count,
    Exists,
    F,
    Max,
    OuterRef,
    Prefetch,
    Subquery,
    Value,
    When,
)
from django.db.models.functions import Coalesce, JSONObject

from domain.recruteur.value_objects.categorie_etapes_recrutement import (
    CategorieEtapeRecrutement,
)
from domain.recruteur.value_objects.roles import (
    AgentOrganismeRole,
    AgentRecrutementRole,
)
from infrastructure.django_apps.candidate.models.candidature import CandidatureModel
from infrastructure.django_apps.recruteur.models.etape import EtapeModel
from infrastructure.django_apps.recruteur.models.organisme import OrganismeModel
from infrastructure.django_apps.referentiel.models.offer import OfferModel
from infrastructure.django_apps.tag.mixins import TaggedModelMixin, TaggedQuerySet
from infrastructure.django_apps.users.fields import agent_fk
from infrastructure.django_apps.utils.models import BaseDatedModel, related_model


def _candidatures_subquery(aggregate, *, categorie: str | None = None) -> Subquery:
    candidatures = CandidatureModel.objects.filter(etape__recrutement=OuterRef("pk"))
    if categorie is not None:
        candidatures = candidatures.filter(etape__categorie=categorie)
    return Subquery(
        candidatures.order_by()
        .values("etape__recrutement")
        .annotate(valeur=aggregate)
        .values("valeur")
    )


def _version_of(
    queryset: models.QuerySet, recrutement_path: str, **aggregates
) -> Subquery:
    return Subquery(
        queryset.filter(**{recrutement_path: OuterRef("pk")})
        .order_by()
        .values(recrutement_path)
        .annotate(version=JSONObject(**aggregates))
        .values("version")
    )


def recrutement_role_of(recrutement_id, agent_id) -> Subquery:
    return Subquery(
        RecrutementAgentModel.objects.by_recrutement_and_agent(
            recrutement_id, agent_id
        ).values("role")[:1]
    )


class RecrutementQuerySet(models.QuerySet):
    def active_by_id(self, recrutement_id) -> "RecrutementQuerySet":
        return self.filter(pk=recrutement_id, organisme__supprime_le__isnull=True)

    def with_list_version(self, utilisateur_id) -> "RecrutementQuerySet":
        conversation_model = related_model(CandidatureModel, "conversations")
        message_model = related_model(conversation_model, "messages")
        lecture_model = related_model(conversation_model, "lectures")
        candidature_tag_model = related_model(CandidatureModel, "tags_liaisons")
        by_conversation = "conversation__candidature__etape__recrutement"
        return self.annotate(
            list_version=JSONObject(
                updated_at=F("updated_at"),
                etapes=_version_of(
                    EtapeModel.objects.all(),
                    "recrutement",
                    count=Count("pk"),
                    updated_at=Max("updated_at"),
                ),
                candidatures=_version_of(
                    CandidatureModel.objects.all(),
                    "etape__recrutement",
                    count=Count("pk"),
                    updated_at=Max("updated_at"),
                ),
                messages=_version_of(
                    message_model._default_manager.all(),
                    by_conversation,
                    created_at=Max("created_at"),
                ),
                lectures=_version_of(
                    lecture_model._default_manager.filter(utilisateur=utilisateur_id),
                    by_conversation,
                    read_at=Max("read_at"),
                ),
                tags=_version_of(
                    candidature_tag_model._default_manager.all(),
                    "candidature__etape__recrutement",
                    count=Count("pk"),
                    created_at=Max("created_at"),
                    tag_updated_at=Max("tag__updated_at"),
                ),
            )
        )

    def with_organisme(self) -> "RecrutementQuerySet":
        return self.select_related("organisme")

    def by_organisme(self, organisme_id) -> "RecrutementQuerySet":
        return self.filter(organisme_id=organisme_id)

    def by_organisme_and_recrutement(
        self, organisme_id, recrutement_id
    ) -> "RecrutementQuerySet":
        return self.by_organisme(organisme_id).filter(pk=recrutement_id)

    def by_organisme_and_recrutements(
        self, organisme_id, recrutement_ids
    ) -> "RecrutementQuerySet":
        return self.by_organisme(organisme_id).filter(pk__in=recrutement_ids)

    def actives(self) -> "RecrutementQuerySet":
        return self.filter(offre__archived_at__isnull=True)

    def archived(self) -> "RecrutementQuerySet":
        return self.filter(offre__archived_at__isnull=False)

    def by_agent(self, agent_id) -> "RecrutementQuerySet":
        return self.filter(
            agents_liaisons__agent_id=str(agent_id),
            agents_liaisons__date_revocation__isnull=True,
        )

    def by_sole_responsable(self, agent_id) -> "RecrutementQuerySet":
        responsables = RecrutementAgentModel.objects.responsables().filter(
            recrutement=OuterRef("pk")
        )
        return self.filter(Exists(responsables.filter(agent_id=agent_id))).exclude(
            Exists(responsables.exclude(agent_id=agent_id))
        )

    def with_offre(self) -> "RecrutementQuerySet":
        return self.select_related("offre")

    def with_detail(self) -> "RecrutementQuerySet":
        return (
            self.with_organisme()
            .with_offre()
            .prefetch_related("etapes", "offre__localisations")
        )

    def with_responsables(self) -> "RecrutementQuerySet":
        return self.prefetch_related(
            Prefetch(
                "agents_liaisons",
                queryset=RecrutementAgentModel.objects.responsables().select_related(
                    "agent__utilisateur"
                ),
                to_attr="responsables",
            )
        )

    def with_candidatures_total(self) -> "RecrutementQuerySet":
        return self.annotate(
            candidatures_total=Coalesce(_candidatures_subquery(Count("pk")), 0)
        )

    def with_compteurs_candidatures(self) -> "RecrutementQuerySet":
        return self.with_candidatures_total().annotate(
            derniere_activite=Coalesce(
                _candidatures_subquery(Max("updated_at")),
                F("offre__publication_date"),
            ),
            candidatures_a_traiter=Coalesce(
                _candidatures_subquery(
                    Count("pk"), categorie=CategorieEtapeRecrutement.ENTREE.value
                ),
                0,
            ),
            candidatures_en_cours=Coalesce(
                _candidatures_subquery(
                    Count("pk"), categorie=CategorieEtapeRecrutement.EN_COURS.value
                ),
                0,
            ),
        )

    def with_recrute(self) -> "RecrutementQuerySet":
        return self.prefetch_related(
            Prefetch(
                "etapes",
                queryset=EtapeModel.objects.filter(
                    categorie=CategorieEtapeRecrutement.ACCEPTE.value
                ).prefetch_related(
                    Prefetch(
                        "candidatures",
                        queryset=CandidatureModel.objects.select_related(
                            "candidat__utilisateur"
                        ),
                    )
                ),
                to_attr="etapes_acceptees",
            )
        ).annotate(
            nb_candidatures_acceptees=Coalesce(
                _candidatures_subquery(
                    Count("pk"), categorie=CategorieEtapeRecrutement.ACCEPTE.value
                ),
                0,
            ),
            finalise=Case(
                When(nb_candidatures_acceptees__gt=0, then=Value(True)),
                default=Value(False),
                output_field=BooleanField(),
            ),
        )

    def with_role_of(self, agent_id) -> "RecrutementQuerySet":
        return self.annotate(
            recrutement_role=Subquery(
                RecrutementAgentModel.objects.by_recrutement_and_agent(
                    OuterRef("pk"), agent_id
                ).values("role")[:1]
            )
        )

    def with_organisme_role(self, role: AgentOrganismeRole) -> "RecrutementQuerySet":
        return self.annotate(organisme_role=Value(role.value))


class RecrutementModel(models.Model):
    offre = models.OneToOneField(
        OfferModel,
        on_delete=models.PROTECT,
        # to be noticed : offre is the PK
        primary_key=True,
        db_column="id",
        related_name="recrutement",
    )
    organisme = models.ForeignKey(
        OrganismeModel,
        on_delete=models.PROTECT,
        db_column="organisme_id",
        related_name="recrutements",
    )
    ordre_etapes = models.JSONField(
        help_text=(
            "Liste ordonnée des UUID d'étapes (str) — ordre d'affichage "
            "Kanban uniquement. L'appartenance réelle est portée par "
            "EtapeModel.recrutement (FK), jamais par ce champ."
        ),
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = RecrutementQuerySet.as_manager()

    list_version: dict

    class Meta:
        db_table = "recrutement"
        verbose_name = "Recrutement"
        verbose_name_plural = "Recrutements"

    def __str__(self) -> str:
        return str(self.offre)


class RecrutementAgentQuerySet(TaggedQuerySet):
    def active(self) -> "RecrutementAgentQuerySet":
        return self.filter(date_revocation__isnull=True)

    def responsables(self) -> "RecrutementAgentQuerySet":
        return (
            self.active()
            .filter(role=AgentRecrutementRole.RESPONSABLE.value)
            .order_by("created_at")
        )

    def is_responsable_dans_organisme(self, agent_id, organisme_id) -> bool:
        return (
            self.responsables()
            .filter(agent_id=agent_id, recrutement__organisme_id=organisme_id)
            .exists()
        )

    def active_by_agent_in_organisme(
        self, agent_id: UUID, organisme_id: UUID
    ) -> "RecrutementAgentQuerySet":
        return self.active().filter(
            agent_id=agent_id, recrutement__organisme_id=organisme_id
        )

    def organisme_as_responsable(self, agent_id) -> "RecrutementAgentQuerySet":
        return (
            self.responsables().filter(agent_id=agent_id).select_related("recrutement")
        )

    def by_recrutement(self, recrutement_id) -> "RecrutementAgentQuerySet":
        return (
            self.select_related("agent__utilisateur")
            .active()
            .filter(recrutement_id=recrutement_id)
            .order_by("created_at")
        )

    def by_recrutement_and_agent(
        self, recrutement_id, agent_id
    ) -> "RecrutementAgentQuerySet":
        return self.active().filter(
            recrutement_id=recrutement_id,
            agent_id=agent_id,
        )

    def get_all_by_agent_and_recrutements(
        self, agent_id, recrutement_ids
    ) -> "RecrutementAgentQuerySet":
        return self.filter(agent_id=agent_id, recrutement_id__in=recrutement_ids)

    def with_demandeur_role(
        self, role: AgentOrganismeRole
    ) -> "RecrutementAgentQuerySet":
        return self.annotate(demandeur_role=Value(role.value))


class RecrutementAgentModel(TaggedModelMixin, BaseDatedModel):
    recrutement = models.ForeignKey(
        RecrutementModel,
        on_delete=models.CASCADE,
        db_column="recrutement_id",
        related_name="agents_liaisons",
    )
    agent = agent_fk(related_name="recrutements_agents")
    role = models.CharField(
        max_length=20,
        choices=[(r.value, r.value) for r in AgentRecrutementRole],
        default=AgentRecrutementRole.CONTRIBUTEUR.value,
    )
    date_revocation = models.DateTimeField(null=True, blank=True)

    objects = RecrutementAgentQuerySet.as_manager()

    class Meta:
        db_table = "recrutement_agent"
        verbose_name = "Agent de recrutement"
        verbose_name_plural = "Agents de recrutement"
        constraints = [
            models.UniqueConstraint(
                fields=["recrutement_id", "agent_id"],
                name="unique_recrutement_agent",
            )
        ]

    def __str__(self) -> str:
        return str(self.id)
