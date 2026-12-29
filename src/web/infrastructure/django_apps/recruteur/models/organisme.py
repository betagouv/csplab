import re
from collections.abc import Sequence
from uuid import UUID, uuid4

from django.contrib.postgres.fields import ArrayField
from django.db import models
from django.db.models import (
    Count,
    Exists,
    F,
    Func,
    OuterRef,
    Prefetch,
    Q,
    Subquery,
    Value,
)
from django.db.models.functions import Coalesce, Greatest
from referentiel.value_objects.verse import Verse

from domain.recruteur.errors.organisme_recruteur_errors import (
    ConfigurationEtapesInvalide,
)
from domain.recruteur.value_objects.etape_data import EtapeData
from domain.recruteur.value_objects.roles import AgentOffreRole, AgentOrganismeRole
from infrastructure.django_apps.recruteur.enums.etape_par_defaut import EtapeParDefaut
from infrastructure.django_apps.users.fields import agent_fk
from infrastructure.django_apps.utils.models import BaseDatedModel, related_model

SEUIL_RECHERCHE = 3
_SIRET_PARTIEL = re.compile(r"[\d ]+")


def _count_subquery(queryset: models.QuerySet) -> Coalesce:
    return Coalesce(
        Subquery(
            queryset.order_by()
            .values("organisme_id")
            .annotate(total=Count("pk"))
            .values("total")
        ),
        0,
    )


class _TreePath(Func):
    output_field = ArrayField(models.TextField())
    template = """(
        WITH RECURSIVE tree (next_id, referentiels, path, height) AS (
            SELECT %(expressions)s, ARRAY[]::text[], 0
            UNION ALL
            SELECT node.parent_id, referentiels,
                ARRAY[node.nom::text, node.id::text] || path, height + 1
            FROM organisme node
            JOIN tree ON node.id = tree.next_id
            WHERE node.supprime_le IS NULL AND node.referentiel = ANY(referentiels)
                AND height < 10
        )
        SELECT path FROM tree ORDER BY height DESC LIMIT 1
    )"""


class OrganismeQuerySet(models.QuerySet):
    def actives(self) -> "OrganismeQuerySet":
        return self.filter(supprime_le__isnull=True)

    def open(self) -> "OrganismeQuerySet":
        return self.actives().filter(gestion_ats=True)

    # Excludes deleted organismes, as RecrutementQuerySet.active_by_id
    def by_id(self, organisme_id) -> "OrganismeQuerySet":
        return self.actives().filter(pk=organisme_id)

    def by_organisme_ids(self, organisme_ids) -> "OrganismeQuerySet":
        return self.filter(pk__in=organisme_ids)

    def with_counts(self) -> "OrganismeQuerySet":
        recrutement_model = related_model(self.model, "recrutements")
        agents = OrganismeAgentModel.objects.filter(organisme_id=OuterRef("pk"))
        return self.annotate(
            number_agents=_count_subquery(agents.active()),
            number_published_offers=_count_subquery(
                recrutement_model._default_manager.actives().filter(  # type: ignore[attr-defined]
                    organisme_id=OuterRef("pk")
                )
            ),
            max_agent_updated=Subquery(
                agents.order_by("-updated_at").values("updated_at")[:1]
            ),
            last_activity_date=Greatest(
                "updated_at",
                Coalesce("max_agent_updated", "updated_at"),
            ),
            managed_ats=Coalesce("gestion_ats", Value(False)),
        )

    def with_superviseurs_actifs(self) -> "OrganismeQuerySet":
        return self.prefetch_related(
            Prefetch(
                "agents_liaisons",
                queryset=OrganismeAgentModel.objects.active()
                .filter(role=AgentOrganismeRole.SUPERVISEUR.value)
                .select_related("agent__utilisateur")
                .order_by(
                    "agent__utilisateur__last_name",
                    "agent__utilisateur__first_name",
                ),
                to_attr="superviseurs_actifs",
            )
        )

    def by_versants(self, versants: Sequence[Verse] | None) -> "OrganismeQuerySet":
        if not versants:
            return self
        return self.filter(versant__in=[versant.value for versant in versants])

    def by_siret(self, siret: str | None) -> "OrganismeQuerySet":
        if not siret:
            return self
        return self.filter(siret=siret)

    def search_name(self, name: str | None) -> "OrganismeQuerySet":
        if not name:
            return self
        return self.filter(nom__unaccent__icontains=name)

    def search_siret(self, siret: str | None) -> "OrganismeQuerySet":
        if not siret:
            return self
        return self.filter(siret__startswith="".join(siret.split()))

    def by_partial_siret(self, siret: str | None) -> "OrganismeQuerySet":
        if not siret:
            return self
        return self.filter(siret__contains="".join(siret.split()))

    def search(self, term: str | None) -> "OrganismeQuerySet":
        term = (term or "").strip()
        if len("".join(term.split())) < SEUIL_RECHERCHE:
            return self
        if _SIRET_PARTIEL.fullmatch(term):
            return self.search_siret(term)
        return self.search_name(term)

    def by_department(self, department: str | None) -> "OrganismeQuerySet":
        if not department:
            return self
        return self.filter(localisation__department=department)

    def by_departments(self, departments: Sequence[str] | None) -> "OrganismeQuerySet":
        if not departments:
            return self
        return self.filter(localisation__department__in=departments)

    def by_referentiels(self, referentiels: Sequence[str]) -> "OrganismeQuerySet":
        return self.filter(referentiel__in=referentiels)

    def by_referentiel(self, referentiel: str | None) -> "OrganismeQuerySet":
        if not referentiel:
            return self
        return self.filter(referentiel=referentiel)

    def descendants_of(self, parent: "OrganismeModel | None") -> "OrganismeQuerySet":
        if parent is None:
            return self
        return self.filter(
            parent_id__isnull=False, tree_path__contains=[str(parent.pk)]
        ).exclude(pk=parent.pk)

    def with_children(self) -> "OrganismeQuerySet":
        children = OrganismeModel.objects.actives().filter(parent_id=OuterRef("pk"))
        return self.filter(Exists(children))

    def tree_order(self, referentiels: Sequence[str]) -> "OrganismeQuerySet":
        value = Value(list(referentiels), ArrayField(models.TextField()))
        return self.annotate(tree_path=_TreePath(F("pk"), value)).order_by("tree_path")

    def etapes_of(self, organisme_id) -> "OrganismeQuerySet":
        return self.filter(pk=organisme_id).only("id", "etapes")

    def holding_sirets(
        self, sirets: Sequence[str], excluding_ids: Sequence[UUID]
    ) -> "OrganismeQuerySet":
        return self.filter(siret__in=sirets).exclude(pk__in=excluding_ids)

    def by_referentiel_and_external_id_pairs(
        self, pairs: list[tuple[str, str]]
    ) -> "OrganismeQuerySet":
        if not pairs:
            return self.none()
        query = Q()
        for referentiel, external_id in pairs:
            query |= Q(referentiel=referentiel, external_id=external_id)
        return self.filter(query)

    def ids_by_referentiel_and_external_id(
        self, pairs: list[tuple[str, str]]
    ) -> dict[tuple[str, str], UUID]:
        rows = self.by_referentiel_and_external_id_pairs(pairs).values_list(
            "id", "referentiel", "external_id"
        )
        return {
            (referentiel, external_id): organisme_id
            for organisme_id, referentiel, external_id in rows
        }

    def stable_order(self) -> "OrganismeQuerySet":
        return self.order_by("nom", "id")

    def most_recently_updated_first(self) -> "OrganismeQuerySet":
        return self.order_by("-updated_at", "id")


class OrganismeModel(BaseDatedModel):
    nom = models.CharField(max_length=255)
    versant = models.CharField(
        max_length=10,
        choices=[(v.value, v.value) for v in Verse],
    )
    siret = models.CharField(max_length=14, unique=True)
    external_id = models.CharField(max_length=50, null=True, blank=True)
    referentiel = models.CharField(max_length=50, null=True, blank=True)
    millesime = models.CharField(max_length=25, null=True, blank=True)
    gestion_ats = models.BooleanField(null=True, blank=True, default=False)
    date_creation = models.DateTimeField(null=True, blank=True)
    date_derniere_activite = models.DateTimeField(null=True, blank=True)
    parent_id = models.UUIDField(null=True, blank=True)
    localisation = models.JSONField(null=True, blank=True)
    supprime_le = models.DateTimeField(null=True, blank=True, db_index=True)
    etapes = models.JSONField(
        null=True,
        blank=True,
        help_text=(
            "Ordered recruitment steps. "
            "Each item: {'entity_id': str, 'categorie': str, 'nom': str}"
        ),
    )
    etapes_with_actions: list[dict]

    objects = OrganismeQuerySet.as_manager()

    class Meta:
        db_table = "organisme"
        verbose_name = "Organisme"
        verbose_name_plural = "Organismes"

    def __str__(self) -> str:
        return str(self.id)

    def initialize_default_etapes(self) -> None:
        self.etapes = [
            {
                "entity_id": str(uuid4()),
                "categorie": etape.categorie.value,
                "nom": etape.nom,
            }
            for etape in EtapeParDefaut
        ]

    def move_dependents_to(self, target_id: UUID) -> None:
        # The target may not exist yet: foreign keys are checked at commit.
        self._move_agents_to(target_id)
        self.recrutements.update(organisme_id=target_id)
        self.offers.update(organisme_id=target_id)
        self.talentsoft_organismes.update(organisme_id=target_id)
        OrganismeModel.objects.filter(parent_id=self.pk).update(parent_id=target_id)

        target_tags = {
            (tag.name.lower(), tag.category): tag
            for tag in self.tags.model.objects.filter(organisme_id=target_id)
        }
        for tag in self.tags.all():
            same_tag = target_tags.get((tag.name.lower(), tag.category))
            if same_tag is None:
                self.tags.filter(pk=tag.pk).update(organisme_id=target_id)
                continue
            # Tag links left behind are deleted with this organisme.
            tag.recrutement_agents_liaisons.update(tag=same_tag)
            tag.candidatures_liaisons.exclude(
                candidature_id__in=same_tag.candidatures_liaisons.values(
                    "candidature_id"
                )
            ).update(tag=same_tag)
            tag.notes_liaisons.exclude(
                note_id__in=same_tag.notes_liaisons.values("note_id")
            ).update(tag=same_tag)

    def _move_agents_to(self, target_id: UUID) -> None:
        # Only links granting access today move: revoked links, or every link
        # of a deleted organisme, are deleted with this organisme.
        if self.supprime_le is not None:
            return
        active_links = self.agents_liaisons.active()
        target_links = {
            link.agent_id: link
            for link in OrganismeAgentModel.objects.filter(
                organisme_id=target_id, agent_id__in=active_links.values("agent_id")
            )
        }
        active_links.exclude(agent_id__in=target_links).update(organisme_id=target_id)

        # An agent already linked to the target keeps an active link with the
        # strongest of both roles.
        superviseur = AgentOrganismeRole.SUPERVISEUR.value
        offre_roles_by_strength = [role.value for role in AgentOffreRole]
        for link in active_links.filter(agent_id__in=target_links):
            target_link = target_links[link.agent_id]
            roles = {link.role}
            offre_roles = {link.offre_role}
            if target_link.date_revocation is None:
                roles.add(target_link.role)
                offre_roles.add(target_link.offre_role)
            if superviseur in roles:
                target_link.role = superviseur
                target_link.offre_role = AgentOffreRole.LECTEUR.value
            else:
                target_link.role = AgentOrganismeRole.AGENT.value
                target_link.offre_role = min(
                    offre_roles, key=offre_roles_by_strength.index
                )
            target_link.date_revocation = None
            target_link.save(
                update_fields=["role", "offre_role", "date_revocation", "updated_at"]
            )

    def mettre_a_jour_etapes(
        self, etapes: Sequence[EtapeData]
    ) -> list[tuple[UUID, str]]:
        anciennes = {
            UUID(etape["entity_id"]): (rang, etape)
            for rang, etape in enumerate(self.etapes or [])
        }
        nouvelles = []
        changements = []
        for rang, etape in enumerate(etapes):
            if etape.etape_uuid is None:
                etape_id = uuid4()
                changements.append((etape_id, "EtapeAjoutee"))
            else:
                etape_id = etape.etape_uuid
                if etape_id not in anciennes:
                    raise ConfigurationEtapesInvalide(f"Étape inconnue : {etape_id}")
                ancien_rang, ancienne = anciennes[etape_id]
                if ancienne["categorie"] != etape.categorie.value:
                    raise ConfigurationEtapesInvalide(
                        "La catégorie d'une étape existante ne peut pas changer"
                    )
                if ancienne["nom"] != etape.nom:
                    changements.append((etape_id, "EtapeRenommee"))
                if ancien_rang != rang:
                    changements.append((etape_id, "EtapeReordonnee"))
            nouvelles.append(
                {
                    "entity_id": str(etape_id),
                    "categorie": etape.categorie.value,
                    "nom": etape.nom,
                }
            )
        conservees = {etape.etape_uuid for etape in etapes}
        changements += [
            (etape_id, "EtapeSupprimee")
            for etape_id in anciennes
            if etape_id not in conservees
        ]
        self.etapes = nouvelles
        return changements


class OrganismeAgentQuerySet(models.QuerySet):
    def active(self) -> "OrganismeAgentQuerySet":
        return self.filter(date_revocation__isnull=True)

    def revoked(self) -> "OrganismeAgentQuerySet":
        return self.filter(date_revocation__isnull=False)

    def by_organisme(self, organisme_id: UUID) -> "OrganismeAgentQuerySet":
        return self.filter(organisme_id=organisme_id)

    def any_status_by_organisme_and_agent(
        self, organisme_id: UUID, agent_id: UUID
    ) -> "OrganismeAgentQuerySet":
        return self.filter(organisme_id=organisme_id, agent_id=agent_id)

    def with_agent_profile(self) -> "OrganismeAgentQuerySet":
        return self.select_related("agent__utilisateur")

    def by_agent(self, agent_id) -> "OrganismeAgentQuerySet":
        return self.active().filter(
            agent_id=agent_id, organisme__supprime_le__isnull=True
        )

    def with_organisme(self) -> "OrganismeAgentQuerySet":
        return self.select_related("organisme")

    def by_organisme_and_agent(
        self, organisme_id, agent_id
    ) -> "OrganismeAgentQuerySet":
        return self.active().filter(
            organisme_id=organisme_id,
            agent_id=agent_id,
        )

    def revoked_by_organisme_and_agent(
        self, organisme_id, agent_id
    ) -> "OrganismeAgentQuerySet":
        return self.filter(
            organisme_id=organisme_id,
            agent_id=agent_id,
            date_revocation__isnull=False,
        )


class OrganismeAgentModel(BaseDatedModel):
    organisme = models.ForeignKey(
        OrganismeModel,
        on_delete=models.CASCADE,
        db_column="organisme_id",
        related_name="agents_liaisons",
    )
    agent = agent_fk(related_name="organismes_agents")
    role = models.CharField(
        max_length=20,
        choices=[(r.value, r.value) for r in AgentOrganismeRole],
        default=AgentOrganismeRole.AGENT.value,
    )
    offre_role = models.CharField(
        max_length=20,
        choices=[(r.value, r.value) for r in AgentOffreRole],
        default=AgentOffreRole.LECTEUR.value,
        db_default=AgentOffreRole.LECTEUR.value,
    )
    date_revocation = models.DateTimeField(null=True, blank=True)

    objects = OrganismeAgentQuerySet.as_manager()

    class Meta:
        db_table = "organisme_agent"
        verbose_name = "Agent d'organisme"
        verbose_name_plural = "Agents d'organisme"
        constraints = [
            models.UniqueConstraint(
                fields=["organisme_id", "agent_id"],
                name="unique_organisme_agent",
            ),
            models.CheckConstraint(
                condition=Q(offre_role__in=[r.value for r in AgentOffreRole]),
                name="organisme_agent_offre_role_valid",
            ),
            models.CheckConstraint(
                condition=Q(role=AgentOrganismeRole.AGENT.value)
                | Q(offre_role=AgentOffreRole.LECTEUR.value),
                name="organisme_agent_offre_role_only_for_agent",
            ),
            models.CheckConstraint(
                condition=Q(date_revocation__isnull=True)
                | Q(offre_role=AgentOffreRole.LECTEUR.value),
                name="organisme_agent_offre_role_reset_on_revocation",
            ),
        ]

    def __str__(self) -> str:
        return str(self.id)
