from datetime import datetime

from django.conf import settings
from drf_spectacular.utils import extend_schema_field
from referentiel.value_objects.category import Category
from referentiel.value_objects.contract_kind import ContractKind
from referentiel.value_objects.experience_level import ExperienceLevel
from referentiel.value_objects.language_level import LanguageLevel
from referentiel.value_objects.offer_conditions import (
    JobVacancyStatus,
    Management,
    WorkingPlace,
    WorkingTime,
)
from referentiel.value_objects.offer_nature import OfferNature
from referentiel.value_objects.siret import SIRET
from referentiel.value_objects.verse import Verse
from rest_framework import serializers

from application.recruteur.services.get_candidature import CandidatureDetail
from domain.recruteur.value_objects.categorie_etapes_recrutement import (
    CategorieEtapeRecrutement,
)
from domain.recruteur.value_objects.roles import (
    AgentOffreRole,
    AgentOrganismeRole,
    AgentRecrutementRole,
)
from infrastructure.django_apps.candidate.enums.type_document import TypeDocument
from infrastructure.django_apps.candidate.models.candidature import CandidatureModel
from infrastructure.django_apps.candidate.models.document import DocumentModel
from infrastructure.django_apps.commons.enums import (
    AuditAction,
    AuditChangedField,
    AuditDetailCause,
    AuditDetailType,
    AuditEventType,
    AuditRelatedType,
)
from infrastructure.django_apps.commons.models import AuditLogModel
from infrastructure.django_apps.messagerie.models import (
    ConversationModel,
    MessageDocumentModel,
    MessageModel,
)
from infrastructure.django_apps.recruteur.enums.motif_refus import MotifRefus
from infrastructure.django_apps.recruteur.models.etape import (
    EtapeModel,
    etapes_ordonnees,
)
from infrastructure.django_apps.recruteur.models.note import NoteModel
from infrastructure.django_apps.recruteur.models.organisme import (
    OrganismeAgentModel,
    OrganismeModel,
)
from infrastructure.django_apps.recruteur.models.recrutement import (
    RecrutementAgentModel,
    RecrutementModel,
)
from infrastructure.django_apps.referentiel.models.offer import (
    SORT_FIELDS,
    OfferModel,
    OfferStatus,
    UnpublicationReason,
)
from infrastructure.django_apps.referentiel.models.offer_localisation import (
    OfferLocalisationModel,
)
from infrastructure.django_apps.tag.models import TagCategory, TagColor, TagModel
from infrastructure.django_apps.users.models import ProfilAgentModel
from presentation.commons.pagination import MAX_PAGE_SIZE
from presentation.commons.serializers import (
    OrganismeSerializer,
    authorized_actions_field,
    etape_actions_field,
    offre_actions_field,
)

# Single source of choices for every `categorie` field of an etape. drf-spectacular
# names enums after the field, so serializers declaring the same field with different
# choices would collide on one name (and emit a warning / suffixed duplicate enum).
# Identical choices are merged into a single component: do not inline another list.
CATEGORIE_ETAPE_CHOICES = [(c.name, c.value) for c in CategorieEtapeRecrutement]


class ListOrganismesFiltersSerializer(serializers.Serializer):
    filter = serializers.CharField(
        required=False,
        allow_blank=True,
        max_length=100,
        source="recherche",
        help_text=(
            "Recherche (3 caractères minimum, sinon ignorée) : SIRET si le terme "
            "ne contient que des chiffres et des espaces, sinon nom "
            "(insensible à la casse et aux accents)."
        ),
    )


class AgentSummarySerializer(serializers.Serializer):
    uuid = serializers.UUIDField(source="agent_id")
    prenom = serializers.CharField(source="agent.utilisateur.first_name")
    nom = serializers.CharField(source="agent.utilisateur.last_name")
    email = serializers.EmailField(source="agent.utilisateur.email")
    pending = serializers.BooleanField(source="agent.pending")


class OrganismesListSerializer(serializers.ModelSerializer):
    uuid = serializers.UUIDField(source="id")
    superviseurs = AgentSummarySerializer(
        source="superviseurs_actifs", many=True, read_only=True
    )
    gestion_ats = serializers.BooleanField(source="managed_ats")
    date_derniere_activite = serializers.DateTimeField(source="last_activity_date")
    date_creation = serializers.DateTimeField(source="created_at")
    nombre_agents = serializers.IntegerField(source="number_agents")
    nombre_offres_publiees = serializers.IntegerField(source="number_published_offers")
    authorized_actions = authorized_actions_field()

    class Meta:
        model = OrganismeModel
        fields = (
            "uuid",
            "nom",
            "versant",
            "siret",
            "superviseurs",
            "gestion_ats",
            "date_derniere_activite",
            "date_creation",
            "nombre_agents",
            "nombre_offres_publiees",
            "authorized_actions",
        )
        extra_kwargs = {"siret": {"min_length": 14}}


class CreateOrganismeSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrganismeModel
        fields = ["nom", "siret", "versant", "gestion_ats"]
        extra_kwargs = {
            # duplicates are rejected by the create_organisme service
            "siret": {"min_length": 14, "validators": []},
            "gestion_ats": {"required": True, "allow_null": False},
        }

    def validate_siret(self, value: str) -> str:
        try:
            return SIRET(code=value).code
        except ValueError as exc:
            raise serializers.ValidationError("SIRET invalide.") from exc


class OrganismeDetailSerializer(serializers.ModelSerializer):
    uuid = serializers.UUIDField(source="id", read_only=True)
    siret = serializers.CharField(min_length=14, max_length=14, read_only=True)
    gestion_ats = serializers.BooleanField(read_only=True)
    date_derniere_activite = serializers.DateTimeField(read_only=True)
    date_creation = serializers.DateTimeField(read_only=True)

    class Meta:
        model = OrganismeModel
        fields = [
            "uuid",
            "nom",
            "versant",
            "siret",
            "gestion_ats",
            "date_derniere_activite",
            "date_creation",
        ]
        read_only_fields = fields


class OrganismeReadSerializer(OrganismeDetailSerializer):
    authorized_actions = authorized_actions_field()

    class Meta(OrganismeDetailSerializer.Meta):
        fields = [*OrganismeDetailSerializer.Meta.fields, "authorized_actions"]
        read_only_fields = fields


class UpdateOrganismeSerializer(serializers.Serializer):
    nom = serializers.CharField()
    versant = serializers.ChoiceField(
        choices=[c.value for c in Verse],
    )
    gestion_ats = serializers.BooleanField()


class EtapeRecrutementSerializer(serializers.Serializer):
    uuid = serializers.UUIDField(source="etape_uuid")
    nom = serializers.CharField()
    categorie = serializers.ChoiceField(choices=CATEGORIE_ETAPE_CHOICES)


class UpdateEtapeRecrutementSerializer(EtapeRecrutementSerializer):
    uuid = serializers.UUIDField(required=False, source="etape_uuid")


class EtapeOrganismeSerializer(EtapeRecrutementSerializer):
    uuid = serializers.UUIDField(source="entity_id")
    categorie = serializers.SerializerMethodField()
    etape_actions = etape_actions_field()

    @extend_schema_field(serializers.ChoiceField(choices=CATEGORIE_ETAPE_CHOICES))
    def get_categorie(self, etape: dict) -> str:
        return CategorieEtapeRecrutement(etape["categorie"]).name


class MotifRefusSerializer(serializers.Serializer):
    value = serializers.ChoiceField(choices=MotifRefus.choices)
    label = serializers.CharField()


class UpdateMotifRefusSerializer(serializers.Serializer):
    motif_refus = serializers.ChoiceField(choices=MotifRefus.choices)


class CandidaturesActivesSerializer(serializers.Serializer):
    total = serializers.IntegerField(source="candidatures_total", allow_null=True)
    a_traiter = serializers.IntegerField(
        source="candidatures_a_traiter", allow_null=True
    )
    en_cours = serializers.IntegerField(source="candidatures_en_cours", allow_null=True)


class CandidaturesTotalSerializer(serializers.Serializer):
    total = serializers.IntegerField(source="candidatures_total")


class UnreadConversationsSerializer(serializers.Serializer):
    unread_conversations = serializers.SerializerMethodField()

    def get_unread_conversations(self, instance: object) -> int:
        return 0


class RecrutementsSerializer(serializers.ModelSerializer):
    unread_conversations = serializers.IntegerField(read_only=True)
    uuid = serializers.UUIDField(source="offre_id")
    intitule = serializers.CharField(source="offre.title")
    reference_csp = serializers.CharField(source="offre.code_emploi_csp")
    nature_offre = serializers.ChoiceField(
        source="offre.offer_nature",
        choices=[(c.name, c.value) for c in OfferNature],
        allow_null=True,
    )
    responsables = AgentSummarySerializer(many=True, read_only=True)
    authorized_actions = authorized_actions_field()

    def to_representation(self, instance: RecrutementModel) -> dict:
        data = super().to_representation(instance)
        data["reference_csp"] = data["reference_csp"] or ""
        data["nature_offre"] = data["nature_offre"] or ""
        return data


class RecrutementsActifsSerializer(RecrutementsSerializer):
    date_publication = serializers.DateTimeField(source="offre.publication_date")
    candidatures = CandidaturesActivesSerializer(source="*", allow_null=True)
    derniere_activite = serializers.DateTimeField()

    class Meta:
        model = RecrutementModel
        fields = [
            "unread_conversations",
            "uuid",
            "intitule",
            "reference_csp",
            "nature_offre",
            "responsables",
            "authorized_actions",
            "date_publication",
            "candidatures",
            "derniere_activite",
        ]


class RecruteField(serializers.CharField):
    def get_attribute(self, instance: RecrutementModel) -> str | None:
        etapes_acceptees = instance.etapes_acceptees  # type: ignore[attr-defined]
        if not etapes_acceptees:
            return None
        candidatures = etapes_acceptees[0].candidatures.all()
        if not candidatures:
            return None
        return candidatures[0].candidat.utilisateur.get_full_name()


class RecrutementsArchivesSerializer(RecrutementsSerializer):
    date_archivage = serializers.DateTimeField(source="offre.archived_at")
    finalise = serializers.BooleanField()
    recrute = RecruteField(allow_null=True)
    candidatures = CandidaturesTotalSerializer(source="*")

    class Meta:
        model = RecrutementModel
        fields = [
            "unread_conversations",
            "uuid",
            "intitule",
            "reference_csp",
            "nature_offre",
            "responsables",
            "authorized_actions",
            "date_archivage",
            "finalise",
            "recrute",
            "candidatures",
        ]


# ---------------------------------------------------------------------------
# Serializers pour la vue détail d'un recrutement (liste)
# ---------------------------------------------------------------------------


class CandidatSerializer(serializers.Serializer):
    uuid = serializers.UUIDField()
    nom = serializers.CharField()
    prenom = serializers.CharField()


class CategorieEtapeField(serializers.ChoiceField):
    def __init__(self, **kwargs):
        super().__init__(
            choices=CATEGORIE_ETAPE_CHOICES,
            read_only=True,
            **kwargs,
        )

    def to_representation(self, value: str) -> str:
        return CategorieEtapeRecrutement(value).name


class EtapeRecrutementModelSerializer(serializers.ModelSerializer):
    uuid = serializers.UUIDField(source="id")
    categorie = CategorieEtapeField()
    motif_refus_required = serializers.BooleanField(read_only=True)

    class Meta:
        model = EtapeModel
        fields = ["uuid", "nom", "categorie", "motif_refus_required"]


class EtapeRecrutementActionsSerializer(EtapeRecrutementModelSerializer):
    etape_actions = etape_actions_field()

    class Meta(EtapeRecrutementModelSerializer.Meta):
        fields = [*EtapeRecrutementModelSerializer.Meta.fields, "etape_actions"]


# Computed fields of RecrutementDetailSerializer. They are plain (not read_only)
# fields overriding get_attribute, rather than SerializerMethodField, so that
# drf-spectacular does not flag them `readOnly` (and the generated TS `readonly`):
# the response schema stays the same as the former plain Serializer.
@extend_schema_field(serializers.BooleanField())
class OffreArchiveeField(serializers.Field):
    def get_attribute(self, instance: RecrutementModel) -> bool:
        return instance.offre.archived_at is not None

    def to_representation(self, value: bool) -> bool:
        return value


class OffreLocalisationSerializer(serializers.ModelSerializer):
    zone_geographique = serializers.CharField(source="area")
    pays = serializers.CharField(source="country")
    region = serializers.CharField(allow_null=True)
    departement = serializers.CharField(source="department", allow_null=True)
    localisation_label = serializers.CharField(source="label")
    latitude = serializers.FloatField(allow_null=True)
    longitude = serializers.FloatField(allow_null=True)

    class Meta:
        model = OfferLocalisationModel
        fields = [
            "zone_geographique",
            "pays",
            "region",
            "departement",
            "localisation_label",
            "latitude",
            "longitude",
        ]


class OffreMetierSerializer(serializers.Serializer):
    code = serializers.CharField(source="code_emploi_csp", allow_null=True)
    libelle = serializers.CharField(source="metier_libelle", allow_null=True)


class OffreLangueSerializer(serializers.Serializer):
    iso_code = serializers.CharField()
    niveau = serializers.ChoiceField(choices=[(c.name, c.value) for c in LanguageLevel])


class OffreCriteresSerializer(serializers.Serializer):
    competences_requises = serializers.CharField(allow_null=True)
    experience = serializers.ChoiceField(
        choices=[(c.name, c.value) for c in ExperienceLevel], allow_null=True
    )
    diplome_niveau = serializers.IntegerField(allow_null=True)
    diplome = serializers.CharField(allow_null=True)
    specialisations = serializers.ListField(
        child=serializers.CharField(), allow_null=True
    )
    langues = OffreLangueSerializer(many=True, allow_null=True)


class OffreConditionsSerializer(serializers.Serializer):
    temps_travail = serializers.ChoiceField(
        choices=[(c.name, c.value) for c in WorkingTime], allow_null=True
    )
    lieu_de_travail = serializers.ChoiceField(
        choices=[(c.name, c.value) for c in WorkingPlace], allow_null=True
    )
    management = serializers.ChoiceField(
        choices=[(c.name, c.value) for c in Management], allow_null=True
    )
    bases_legales = serializers.CharField(allow_null=True)
    note_ouverture_poste_url = serializers.URLField(allow_null=True)
    salaire_titulaire = serializers.CharField(allow_null=True)
    salaire_contractuel = serializers.CharField(allow_null=True)


class OffreDetailSerializer(serializers.ModelSerializer):
    uuid = serializers.UUIDField(source="id")
    intitule = serializers.CharField(source="title")
    statut = serializers.ChoiceField(source="status", choices=OfferStatus.choices)
    motif_depublication = serializers.ChoiceField(
        source="unpublication_reason",
        choices=UnpublicationReason.choices,
        allow_null=True,
        help_text="null si l'offre n'est pas dépubliée.",
    )
    nombre_postes = serializers.IntegerField(source="position_count")
    nature_offre = serializers.ChoiceField(
        source="offer_nature",
        choices=[(c.name, c.value) for c in OfferNature],
        allow_null=True,
    )
    categorie_offre = serializers.ChoiceField(
        source="main_category", choices=[(c.name, c.value) for c in Category]
    )
    localisations = OffreLocalisationSerializer(many=True)
    date_creation = serializers.DateTimeField(source="created_at")
    date_publication = serializers.DateTimeField(source="publication_date")
    date_fin_publication = serializers.DateTimeField(
        source="end_publication_date", allow_null=True
    )
    nombre_candidatures = serializers.IntegerField(
        source="candidatures_total",
        allow_null=True,
        help_text="null si l'offre n'a pas de recrutement.",
    )
    metier = OffreMetierSerializer(source="*")
    profil = serializers.CharField(source="profile")
    employeur = serializers.CharField(source="employer", allow_null=True)
    conditions_exercice = serializers.CharField(
        source="exercise_conditions", allow_null=True
    )
    complements = serializers.CharField(allow_null=True)
    vacance_poste = serializers.ChoiceField(
        source="job_vacancy",
        choices=[(c.name, c.value) for c in JobVacancyStatus],
        allow_null=True,
    )
    date_vacance_poste = serializers.DateTimeField(
        source="job_vacancy_date", allow_null=True
    )
    type_contrat = serializers.ChoiceField(
        source="contract_kind",
        choices=[(c.name, c.value) for c in ContractKind],
        allow_null=True,
    )
    criteres = OffreCriteresSerializer(source="criteria", allow_null=True)
    conditions = OffreConditionsSerializer(allow_null=True)
    offre_actions = offre_actions_field()

    class Meta:
        model = OfferModel
        fields = [
            "uuid",
            "reference",
            "intitule",
            "statut",
            "motif_depublication",
            "nombre_postes",
            "nature_offre",
            "categorie_offre",
            "localisations",
            "date_creation",
            "date_publication",
            "date_fin_publication",
            "nombre_candidatures",
            "metier",
            "mission",
            "profil",
            "employeur",
            "conditions_exercice",
            "complements",
            "vacance_poste",
            "date_vacance_poste",
            "type_contrat",
            "criteres",
            "conditions",
            "offre_actions",
        ]


@extend_schema_field(EtapeRecrutementModelSerializer(many=True))
class EtapesOrdonneesField(serializers.Field):
    def get_attribute(self, instance: RecrutementModel) -> list[EtapeModel]:
        return etapes_ordonnees(instance)

    def to_representation(self, value: list[EtapeModel]) -> list:
        return EtapeRecrutementModelSerializer(value, many=True).data


class RecrutementDetailSerializer(serializers.ModelSerializer):
    uuid = serializers.UUIDField(source="offre_id")
    intitule = serializers.CharField(source="offre.title")
    archive = OffreArchiveeField()
    date_publication = serializers.DateTimeField(source="offre.publication_date")
    localisations = OffreLocalisationSerializer(source="offre.localisations", many=True)
    organisme_recruteur = OrganismeSerializer(source="organisme")
    categorie_offre = serializers.ChoiceField(
        source="offre.main_category", choices=[(c.name, c.value) for c in Category]
    )
    etapes = EtapesOrdonneesField()
    recrutement_role = serializers.ChoiceField(
        choices=[(r.value, r.value) for r in AgentRecrutementRole],
        allow_null=True,
        help_text="Rôle de l'utilisateur courant sur ce recrutement (null si aucun).",
    )
    authorized_actions = authorized_actions_field()

    class Meta:
        model = RecrutementModel
        fields = [
            "uuid",
            "intitule",
            "archive",
            "date_publication",
            "localisations",
            "organisme_recruteur",
            "categorie_offre",
            "etapes",
            "recrutement_role",
            "authorized_actions",
        ]


class TagSerializer(serializers.ModelSerializer):
    uuid = serializers.UUIDField(source="id")
    color = serializers.ChoiceField(choices=TagColor.choices, read_only=True)

    class Meta:
        model = TagModel
        fields = ["uuid", "name", "color"]


# Computed fields of CandidatureListeSerializer: plain fields overriding get_attribute,
# not SerializerMethodField, so drf-spectacular does not flag them `readOnly` and the
# schema stays identical to the former plain Serializer (see OffreArchiveeField).
@extend_schema_field(CandidatSerializer())
class CandidatureCandidatField(serializers.Field):
    def get_attribute(self, instance: CandidatureModel) -> dict:
        utilisateur = instance.candidat.utilisateur
        return {
            "uuid": instance.candidat_id,
            "nom": utilisateur.last_name,
            "prenom": utilisateur.first_name,
        }

    def to_representation(self, value: dict) -> dict:
        return CandidatSerializer(value).data


@extend_schema_field(EtapeRecrutementSerializer())
class CandidatureEtapeField(serializers.Field):
    def get_attribute(self, instance: CandidatureModel) -> dict:
        etape = instance.etape
        return {
            "etape_uuid": etape.id,
            "nom": etape.nom,
            "categorie": CategorieEtapeRecrutement(etape.categorie).name,
        }

    def to_representation(self, value: dict) -> dict:
        return EtapeRecrutementSerializer(value).data


class DerniereActiviteField(serializers.DateTimeField):
    def get_attribute(self, instance: CandidatureModel) -> datetime:
        return instance.updated_by_recruteur or instance.updated_at


class CandidatureListeSerializer(serializers.ModelSerializer):
    unread_conversations = serializers.IntegerField(read_only=True)
    uuid = serializers.UUIDField(source="id")
    date_soumission = serializers.DateTimeField(source="created_at")
    candidat = CandidatureCandidatField()
    date_derniere_activite = DerniereActiviteField()
    etape = CandidatureEtapeField()
    tags = TagSerializer(many=True, read_only=True)

    class Meta:
        model = CandidatureModel
        fields = [
            "unread_conversations",
            "uuid",
            "date_soumission",
            "candidat",
            "date_derniere_activite",
            "etape",
            "tags",
        ]


class RecrutementListeSerializer(serializers.Serializer):
    count = serializers.IntegerField()
    next = serializers.URLField(allow_null=True)
    previous = serializers.URLField(allow_null=True)
    results = CandidatureListeSerializer(many=True)
    etapes = EtapeRecrutementModelSerializer(many=True)


# ---------------------------------------------------------------------------
# Serializers des listes d'offres d'un organisme
# ---------------------------------------------------------------------------


def _sort_choices(*fields: str) -> list[str]:
    return [f"{prefix}{field}" for field in fields for prefix in ("", "-")]


class OffreBrouillonListeQuerySerializer(serializers.Serializer):
    tri = serializers.ChoiceField(
        choices=_sort_choices("reference", "activite"),
        required=False,
        help_text="Préfixe `-` pour un tri décroissant. Par défaut : `-activite`.",
    )


class OffreListeQuerySerializer(serializers.Serializer):
    statut = serializers.ChoiceField(
        choices=[status.value for status in OfferStatus if status != OfferStatus.DRAFT],
        default=OfferStatus.PUBLISHED.value,
    )
    tri = serializers.ChoiceField(
        choices=_sort_choices(*SORT_FIELDS),
        required=False,
        help_text=(
            "Préfixe `-` pour un tri décroissant. Par défaut : `fin_publication` "
            "(publiée), `-depublication` (dépubliée), `-activite` (archivée)."
        ),
    )


class OffreResumeSerializer(serializers.Serializer):
    uuid = serializers.UUIDField(source="id")
    reference = serializers.CharField()
    intitule = serializers.CharField(source="title", allow_blank=True)
    localisations = OffreLocalisationSerializer(many=True)
    responsables = serializers.SerializerMethodField()
    derniere_activite = serializers.DateTimeField(source="updated_at")
    offre_actions = offre_actions_field()

    @extend_schema_field(AgentSummarySerializer(many=True))
    def get_responsables(self, offre: OfferModel) -> list:
        # An offre may have no recrutement
        recrutement = getattr(offre, "recrutement", None)
        responsables = recrutement.responsables if recrutement else []
        return AgentSummarySerializer(responsables, many=True).data


class OffreSerializer(OffreResumeSerializer):
    date_publication = serializers.DateTimeField(source="publication_date")
    date_fin_publication = serializers.DateTimeField(
        source="end_publication_date", allow_null=True
    )
    date_depublication = serializers.SerializerMethodField()
    motif_depublication = serializers.ChoiceField(
        source="unpublication_reason",
        choices=UnpublicationReason.choices,
        allow_null=True,
    )
    nombre_candidatures = serializers.IntegerField(
        source="candidatures_total",
        allow_null=True,
        help_text="null si l'offre n'a pas de recrutement.",
    )

    @extend_schema_field(serializers.DateTimeField(allow_null=True))
    def get_date_depublication(self, offre: OfferModel) -> str | None:
        if offre.status != OfferStatus.UNPUBLISHED:
            return None
        return serializers.DateTimeField().to_representation(offre.status_changed_at)


class OffreCompteursSerializer(serializers.Serializer):
    brouillon = serializers.IntegerField()
    publiee = serializers.IntegerField()
    depubliee = serializers.IntegerField()
    archivee = serializers.IntegerField()


class OffreBrouillonListeSerializer(serializers.Serializer):
    count = serializers.IntegerField()
    next = serializers.URLField(allow_null=True)
    previous = serializers.URLField(allow_null=True)
    results = OffreResumeSerializer(many=True)
    compteurs = OffreCompteursSerializer()


class OffreListeSerializer(serializers.Serializer):
    count = serializers.IntegerField()
    next = serializers.URLField(allow_null=True)
    previous = serializers.URLField(allow_null=True)
    results = OffreSerializer(many=True)
    compteurs = OffreCompteursSerializer()


# ---------------------------------------------------------------------------
# Serializers pour la création d'un profil agent
# ---------------------------------------------------------------------------


class CreateAgentSerializer(serializers.Serializer):
    email = serializers.EmailField()
    organisme_id = serializers.UUIDField()


class AgentSerializer(serializers.Serializer):
    uuid = serializers.UUIDField(source="utilisateur.username")
    email = serializers.EmailField(source="utilisateur.email")
    prenom = serializers.CharField(source="utilisateur.first_name")
    nom = serializers.CharField(source="utilisateur.last_name")
    intitule_poste = serializers.CharField()


# ---------------------------------------------------------------------------
# Serializers pour les agents rattachés à un organisme
# ---------------------------------------------------------------------------


class AgentOrganismeSerializer(serializers.ModelSerializer):
    uuid = serializers.UUIDField(source="agent_id")
    organisme_id = serializers.UUIDField()
    nom = serializers.CharField(source="agent.utilisateur.last_name")
    prenom = serializers.CharField(source="agent.utilisateur.first_name")
    email = serializers.EmailField(source="agent.utilisateur.email")
    pending = serializers.BooleanField(source="agent.pending")
    poste = serializers.CharField(source="agent.intitule_poste")
    role = serializers.ChoiceField(
        choices=[(r.value, r.value) for r in AgentOrganismeRole]
    )
    offre_role = serializers.ChoiceField(
        choices=[(r.value, r.value) for r in AgentOffreRole]
    )
    date_derniere_activite = serializers.DateTimeField(
        source="agent.utilisateur.last_login", allow_null=True
    )
    date_creation_compte = serializers.DateTimeField(
        source="agent.utilisateur.date_joined"
    )
    date_revocation = serializers.DateTimeField(required=False, allow_null=True)

    class Meta:
        model = OrganismeAgentModel
        fields = [
            "uuid",
            "organisme_id",
            "nom",
            "prenom",
            "email",
            "pending",
            "poste",
            "role",
            "offre_role",
            "date_derniere_activite",
            "date_creation_compte",
            "date_revocation",
        ]


class SoleResponsableRecrutementSerializer(serializers.ModelSerializer):
    uuid = serializers.UUIDField(source="offre_id")
    title = serializers.CharField(source="offre.title")

    class Meta:
        model = RecrutementModel
        fields = ["uuid", "title"]


class SetAgentRoleOnOrganismeSerializer(serializers.Serializer):
    agent_id = serializers.UUIDField()
    role = serializers.ChoiceField(
        choices=[(r.value, r.value) for r in AgentOrganismeRole]
    )
    offre_role = serializers.ChoiceField(
        choices=[(r.value, r.value) for r in AgentOffreRole], required=False
    )

    def validate(self, attrs):
        offre_role = attrs.get("offre_role", AgentOffreRole.LECTEUR.value)
        if (
            attrs["role"] == AgentOrganismeRole.SUPERVISEUR.value
            and offre_role != AgentOffreRole.LECTEUR.value
        ):
            raise serializers.ValidationError(
                {"offre_role": "Le rôle sur les offres ne concerne que les agents."}
            )
        return attrs


class UpdateAgentOrganismeSerializer(SetAgentRoleOnOrganismeSerializer):
    date_revocation = serializers.DateTimeField(required=False)


class RechercheAgentQuerySerializer(serializers.Serializer):
    email = serializers.EmailField()


class RechercheOrganismeQuerySerializer(serializers.Serializer):
    nom = serializers.CharField(min_length=3, max_length=255)
    taille = serializers.IntegerField(
        required=False, default=25, min_value=1, max_value=MAX_PAGE_SIZE
    )


class OrganismeRechercheSerializer(serializers.ModelSerializer):
    uuid = serializers.UUIDField(source="id")

    class Meta:
        model = OrganismeModel
        fields = ("uuid", "nom", "siret")


class AgentRechercheSerializer(serializers.ModelSerializer):
    uuid = serializers.UUIDField(source="utilisateur.username")
    email = serializers.EmailField(source="utilisateur.email")
    prenom = serializers.CharField(source="utilisateur.first_name")
    nom = serializers.CharField(source="utilisateur.last_name")

    class Meta:
        model = ProfilAgentModel
        fields = ["uuid", "email", "prenom", "nom", "intitule_poste"]


# ---------------------------------------------------------------------------
# Serializers pour les étiquettes d'un organisme
# ---------------------------------------------------------------------------


class TagDetailSerializer(TagSerializer):
    usage_count = serializers.IntegerField(read_only=True, default=0)

    class Meta(TagSerializer.Meta):
        fields = ["uuid", "name", "category", "color", "usage_count"]


class TagListQuerySerializer(serializers.Serializer):
    category = serializers.ChoiceField(choices=TagCategory.choices, required=False)


class CreateTagSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=25)
    category = serializers.ChoiceField(choices=TagCategory.choices)
    color = serializers.ChoiceField(choices=TagColor.choices, default=TagColor.BLEU)


class UpdateTagSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=25)
    color = serializers.ChoiceField(choices=TagColor.choices)


# ---------------------------------------------------------------------------
# Serializer pour les agents rattachés à un recrutement
# ---------------------------------------------------------------------------


class RecrutementAgentSerializer(serializers.ModelSerializer):
    uuid = serializers.UUIDField(source="agent.utilisateur.username")
    nom = serializers.CharField(source="agent.utilisateur.last_name")
    prenom = serializers.CharField(source="agent.utilisateur.first_name")
    poste = serializers.CharField(source="agent.intitule_poste")
    email = serializers.EmailField(source="agent.utilisateur.email")
    pending = serializers.BooleanField(source="agent.pending")
    recrutement_role = serializers.ChoiceField(
        source="role", choices=[(r.value, r.value) for r in AgentRecrutementRole]
    )
    tags = TagSerializer(many=True, read_only=True)
    authorized_actions = authorized_actions_field()

    class Meta:
        model = RecrutementAgentModel
        fields = [
            "uuid",
            "nom",
            "prenom",
            "poste",
            "email",
            "pending",
            "recrutement_role",
            "tags",
            "authorized_actions",
        ]


class RecrutementAgentRoleSerializer(serializers.Serializer):
    agent_id = serializers.UUIDField()
    recrutement_role = serializers.ChoiceField(
        choices=[(r.value, r.value) for r in AgentRecrutementRole]
    )
    date_revocation_recrutement = serializers.DateTimeField(
        required=False, allow_null=True
    )


class SetRecrutementsResponsableSerializer(serializers.Serializer):
    recrutement_ids = serializers.ListField(
        child=serializers.UUIDField(), allow_empty=False
    )
    agent_id = serializers.UUIDField()


class RecrutementEchecSerializer(serializers.Serializer):
    recrutement_uuid = serializers.UUIDField()
    raison = serializers.CharField()


class SetRecrutementsResponsableResultatSerializer(serializers.Serializer):
    reussites = serializers.ListField(child=serializers.UUIDField())
    echecs = RecrutementEchecSerializer(many=True)


# ---------------------------------------------------------------------------
# Serializer pour les documents attachés à une candidature
# ---------------------------------------------------------------------------


class DocumentListeSerializer(serializers.ModelSerializer):
    uuid = serializers.UUIDField(source="id")
    type = serializers.ChoiceField(source="type_document", choices=TypeDocument.choices)
    depose_par_uuid = serializers.UUIDField(source="depose_par_id")
    depose_par = serializers.CharField(source="depose_par.get_full_name")
    depose_le = serializers.DateTimeField(source="created_at")

    class Meta:
        model = DocumentModel
        fields = [
            "uuid",
            "type",
            "nom_original",
            "content_type",
            "taille",
            "depose_par_uuid",
            "depose_par",
            "depose_le",
        ]


# ---------------------------------------------------------------------------
# Serializers pour les notes attachées à une candidature
# ---------------------------------------------------------------------------


class NoteSerializer(serializers.ModelSerializer):
    uuid = serializers.UUIDField(source="id")
    candidature_id = serializers.UUIDField()
    message = serializers.CharField()
    publie_par_id = serializers.UUIDField()
    publie_par_prenom = serializers.CharField(
        source="publie_par.utilisateur.first_name"
    )
    publie_par_nom = serializers.CharField(source="publie_par.utilisateur.last_name")
    publie_le = serializers.DateTimeField(source="created_at")
    est_privee = serializers.BooleanField()
    authorized_actions = authorized_actions_field()
    tags = TagSerializer(many=True, read_only=True)

    class Meta:
        model = NoteModel
        fields = [
            "uuid",
            "candidature_id",
            "message",
            "publie_par_id",
            "publie_par_prenom",
            "publie_par_nom",
            "publie_le",
            "est_privee",
            "authorized_actions",
            "tags",
        ]


class NoteDetailSerializer(serializers.ModelSerializer):
    uuid = serializers.UUIDField(source="id")
    candidature_id = serializers.UUIDField()
    message = serializers.CharField()
    publie_par_id = serializers.UUIDField()
    est_privee = serializers.BooleanField()
    tags = TagSerializer(many=True, read_only=True)

    class Meta:
        model = NoteModel
        fields = [
            "uuid",
            "candidature_id",
            "message",
            "publie_par_id",
            "est_privee",
            "tags",
        ]


class CreateNoteSerializer(serializers.Serializer):
    message = serializers.CharField()
    est_privee = serializers.BooleanField(required=False, default=False)


class UpdateNoteSerializer(serializers.Serializer):
    message = serializers.CharField()
    est_privee = serializers.BooleanField(required=False)


class NoteVisibiliteSerializer(serializers.Serializer):
    est_privee = serializers.BooleanField()


class AddTagSerializer(serializers.Serializer):
    tag_uuid = serializers.UUIDField()


# ---------------------------------------------------------------------------
# Serializers pour le changement d'étape (batch) de candidatures
# ---------------------------------------------------------------------------


class CandidatureAChangerSerializer(serializers.Serializer):
    candidature_uuid = serializers.UUIDField()


class ChangerEtapeCandidaturesSerializer(serializers.Serializer):
    etape_cible_uuid = serializers.UUIDField()
    candidatures = CandidatureAChangerSerializer(many=True)
    motif_refus = serializers.ChoiceField(choices=MotifRefus.choices, required=False)


class CandidatureEchecSerializer(serializers.Serializer):
    candidature_uuid = serializers.UUIDField()
    raison = serializers.CharField()


class ChangerEtapeResultatSerializer(serializers.Serializer):
    reussites = serializers.ListField(child=serializers.UUIDField())
    echecs = CandidatureEchecSerializer(many=True)


# ---------------------------------------------------------------------------
# Serializers pour le détail d'une candidature
# ---------------------------------------------------------------------------


class EtapeCandidatureDetailSerializer(serializers.Serializer):
    uuid = serializers.UUIDField(source="id")
    nom = serializers.CharField()


class CandidatDetailSerializer(serializers.Serializer):
    uuid = serializers.UUIDField(source="candidat_id")
    prenom = serializers.CharField(source="candidat.utilisateur.first_name")
    nom = serializers.CharField(source="candidat.utilisateur.last_name")
    email = serializers.EmailField(source="candidat.utilisateur.email")
    telephone = serializers.CharField(
        source="candidat.telephone", allow_null=True, required=False
    )
    ville = serializers.CharField(
        source="candidat.ville", allow_null=True, required=False
    )


@extend_schema_field(MotifRefusSerializer(allow_null=True))
class MotifRefusField(serializers.Field):
    def get_attribute(self, instance: CandidatureDetail) -> dict | None:
        candidature = instance.candidature
        if candidature.motif_refus is None:
            return None
        return {
            "value": candidature.motif_refus,
            "label": candidature.get_motif_refus_display(),
        }

    def to_representation(self, value: dict) -> dict:
        return value


class CandidatureDetailSerializer(serializers.Serializer):
    uuid = serializers.UUIDField(source="candidature.id")
    candidat = CandidatDetailSerializer(source="candidature")
    recrutement_intitule = serializers.CharField(
        source="candidature.etape.recrutement.offre.title"
    )
    etapes = EtapeCandidatureDetailSerializer(many=True)
    etape_actuelle = EtapeCandidatureDetailSerializer(source="candidature.etape")
    motif_refus = MotifRefusField(allow_null=True)
    date_candidature = serializers.DateTimeField(source="candidature.created_at")
    date_derniere_maj_candidat = serializers.DateTimeField(
        source="candidature.updated_by_candidate", allow_null=True
    )
    date_derniere_maj_recruteur = serializers.DateTimeField(
        source="candidature.updated_by_recruteur", allow_null=True
    )
    document_uuid = serializers.UUIDField(allow_null=True)
    navigation_candidature_uuids = serializers.ListField(child=serializers.UUIDField())
    tags = TagSerializer(source="candidature.tags", many=True, read_only=True)
    authorized_actions = authorized_actions_field()


# ---------------------------------------------------------------------------
# Serializer pour le journal d'activité d'une candidature
# ---------------------------------------------------------------------------


class AuditLogDetailsSerializer(serializers.Serializer):
    type = serializers.ChoiceField(choices=AuditDetailType.choices, required=False)
    id = serializers.CharField(required=False)
    name = serializers.CharField(required=False)
    color = serializers.CharField(required=False)
    category = serializers.ChoiceField(choices=TagCategory.choices, required=False)
    related_type = serializers.ChoiceField(
        choices=AuditRelatedType.choices, required=False
    )
    related_id = serializers.CharField(required=False)
    role = serializers.CharField(required=False)
    old_role = serializers.CharField(required=False)
    offre_role = serializers.ChoiceField(
        choices=[(r.value, r.value) for r in AgentOffreRole], required=False
    )
    old_offre_role = serializers.CharField(required=False)
    old_id = serializers.CharField(required=False)
    old_name = serializers.CharField(required=False)
    old_color = serializers.CharField(required=False)
    changed_fields = serializers.ListField(
        child=serializers.ChoiceField(choices=AuditChangedField.choices),
        required=False,
    )
    cause = serializers.ChoiceField(choices=AuditDetailCause.choices, required=False)
    is_private = serializers.BooleanField(required=False)
    rejection_reason = serializers.ChoiceField(
        choices=MotifRefus.choices, required=False
    )
    old_rejection_reason = serializers.CharField(required=False)
    statut = serializers.ChoiceField(choices=OfferStatus.choices, required=False)
    ancien_statut = serializers.CharField(required=False)
    motif_depublication = serializers.ChoiceField(
        choices=UnpublicationReason.choices, required=False
    )


class AuditLogSerializer(serializers.ModelSerializer):
    utilisateur_id = serializers.UUIDField(source="actor_id", allow_null=True)
    event_name = serializers.ChoiceField(source="action", choices=AuditAction.choices)
    utilisateur_prenom = serializers.CharField()
    utilisateur_nom = serializers.CharField()
    candidat_prenom = serializers.CharField()
    candidat_nom = serializers.CharField()
    membre_prenom = serializers.CharField()
    membre_nom = serializers.CharField()
    document_name = serializers.CharField()
    conversation_subject = serializers.CharField()
    recrutement_title = serializers.CharField()
    offre_title = serializers.CharField()
    is_note_accessible = serializers.BooleanField()
    details = AuditLogDetailsSerializer()

    class Meta:
        model = AuditLogModel
        fields = [
            "utilisateur_id",
            "utilisateur_prenom",
            "utilisateur_nom",
            "actor_type",
            "occurred_at",
            "event_name",
            "object_type",
            "object_id",
            "details",
            "candidat_prenom",
            "candidat_nom",
            "membre_prenom",
            "membre_nom",
            "document_name",
            "conversation_subject",
            "recrutement_title",
            "offre_title",
            "is_note_accessible",
        ]


class AuditLogListQuerySerializer(serializers.Serializer):
    event_type = serializers.MultipleChoiceField(
        choices=AuditEventType.choices, required=False
    )


# ---------------------------------------------------------------------------
# Serializer pour les conversations d'une candidature
# ---------------------------------------------------------------------------


class ConversationSerializer(serializers.ModelSerializer):
    uuid = serializers.UUIDField(source="id")
    creator = serializers.SerializerMethodField()
    last_message_content = serializers.SerializerMethodField()
    last_message_author = serializers.SerializerMethodField()
    last_message_created_at = serializers.DateTimeField()
    is_unread = serializers.BooleanField(read_only=True)

    class Meta:
        model = ConversationModel
        fields = [
            "uuid",
            "objet",
            "creator",
            "created_at",
            "last_message_content",
            "last_message_author",
            "last_message_created_at",
            "is_unread",
        ]

    def get_creator(self, conversation: ConversationModel) -> str:
        return conversation.premiers_messages[0].auteur.get_full_name()

    def get_last_message_content(self, conversation: ConversationModel) -> str:
        contenu = conversation.derniers_messages[0].contenu
        return contenu[: settings.CONVERSATION_LAST_MESSAGE_CONTENT_MAX_LENGTH]

    def get_last_message_author(self, conversation: ConversationModel) -> str:
        return conversation.derniers_messages[0].auteur.get_full_name()


# ---------------------------------------------------------------------------
# Serializers pour le détail d'une conversation
# ---------------------------------------------------------------------------


class ConversationDocumentSerializer(serializers.ModelSerializer):
    uuid = serializers.UUIDField(source="document_id")
    nom = serializers.CharField(source="document.nom_original")
    type = serializers.ChoiceField(
        choices=TypeDocument.choices, source="document.type_document"
    )
    content_type = serializers.CharField(source="document.content_type")
    taille = serializers.IntegerField(source="document.taille")

    class Meta:
        model = MessageDocumentModel
        fields = ["uuid", "nom", "type", "content_type", "taille"]


class ConversationMessageSerializer(serializers.ModelSerializer):
    uuid = serializers.UUIDField(source="id")
    content = serializers.CharField(source="contenu")
    author = serializers.CharField(source="auteur.get_full_name")
    documents = ConversationDocumentSerializer(source="pieces_jointes", many=True)

    class Meta:
        model = MessageModel
        fields = ["uuid", "content", "author", "created_at", "documents"]


# ---------------------------------------------------------------------------
# Serializers pour la création d'un message ou d'une conversation
# ---------------------------------------------------------------------------

# Signature binaire attendue en tête de fichier, par content type autorisé
SIGNATURES_DOCUMENT = {
    "application/pdf": b"%PDF-",
    "image/png": b"\x89PNG\r\n\x1a\n",
    "image/jpeg": b"\xff\xd8\xff",
}


class CreateMessageSerializer(serializers.Serializer):
    content = serializers.CharField(
        max_length=settings.MESSAGE_CONTENT_MAX_LENGTH, trim_whitespace=False
    )
    documents = serializers.ListField(
        child=serializers.FileField(),
        max_length=settings.MESSAGE_MAX_DOCUMENTS,
        required=False,
        default=list,
    )

    def validate_content(self, content):
        if not content.strip():
            self.fields["content"].fail("blank")
        return content

    def validate_documents(self, documents):
        max_size_mb = settings.MESSAGE_DOCUMENT_MAX_SIZE_MB
        for document in documents:
            if document.size > max_size_mb * 1024 * 1024:
                raise serializers.ValidationError(
                    f"Le fichier {document.name} dépasse la taille maximale "
                    f"de {max_size_mb} Mo."
                )
            signature = SIGNATURES_DOCUMENT.get(document.content_type)
            if (
                document.content_type not in settings.ALLOWED_DOCUMENT_CONTENT_TYPES
                or signature is None
            ):
                raise serializers.ValidationError(
                    f"Format non supporté pour {document.name}. "
                    "Formats acceptés : PDF, PNG, JPEG."
                )
            document.seek(0)
            entete = document.read(len(signature))
            document.seek(0)
            if entete != signature:
                raise serializers.ValidationError(
                    f"Le contenu de {document.name} ne correspond pas à son format."
                )
        return documents


class CreateConversationSerializer(CreateMessageSerializer):
    objet = serializers.CharField(max_length=settings.CONVERSATION_OBJET_MAX_LENGTH)
