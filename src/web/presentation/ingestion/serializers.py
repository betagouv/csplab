from datetime import datetime
from urllib.parse import urlparse
from uuid import UUID, uuid4
from zoneinfo import ZoneInfo

import pycountry
from django.core.validators import RegexValidator
from django.utils import timezone
from drf_spectacular.utils import extend_schema_field
from pydantic import HttpUrl
from pydantic import ValidationError as PydanticValidationError
from referentiel.value_objects.area import GeographicalArea
from referentiel.value_objects.category import Category
from referentiel.value_objects.contract_kind import ContractKind
from referentiel.value_objects.country import Country
from referentiel.value_objects.departement_region import (
    department_belongs_to_region,
    overseas_region_for_department,
    overseas_territory_for_country,
)
from referentiel.value_objects.department import Department
from referentiel.value_objects.diploma import Diploma
from referentiel.value_objects.domaine_fonctionnel import DomaineFonctionnel
from referentiel.value_objects.experience_level import ExperienceLevel
from referentiel.value_objects.job_family_referential import JobFamilyReferential
from referentiel.value_objects.language import FRENCH_SIGN_LANGUAGE_CODE
from referentiel.value_objects.language_level import LanguageLevel
from referentiel.value_objects.localisation import Localisation
from referentiel.value_objects.offer_conditions import (
    JobVacancyStatus,
    Management,
    OpenToMilitary,
    WorkingPlace,
    WorkingTime,
)
from referentiel.value_objects.offer_criteria import OfferCriteria
from referentiel.value_objects.offer_nature import OfferNature
from referentiel.value_objects.region import Region
from referentiel.value_objects.required_document import RequiredDocument
from referentiel.value_objects.siret import SIRET
from referentiel.value_objects.state_diploma import TALENTSOFT_STATE_DIPLOMAS
from referentiel.value_objects.verse import Verse
from rest_framework import serializers

from application.ingestion.context_services.offer_organismes import OfferOrganismes
from application.ingestion.services.list_metiers import list_metiers
from application.ingestion.services.list_public_organismes import (
    PUBLIC_ORGANISME_REFERENTIELS,
)
from application.ingestion.services.metier_functional_areas import (
    get_metier_functional_areas,
)
from application.ingestion.services.upsert_offers import PendingOffer
from infrastructure.django_apps.ingestion.models.source import SourceModel
from infrastructure.django_apps.ingestion.models.talentsoft_organisme import (
    TalentsoftOrganismeModel,
)
from infrastructure.django_apps.recruteur.models.organisme import OrganismeModel
from infrastructure.django_apps.referentiel.models.offer import OfferModel
from presentation.api.fields_mask import apply_fields_mask
from presentation.api.serializers import GenericErrorSerializer
from presentation.commons.countries import COUNTRY_NAMES
from presentation.commons.markdown import forbidden_markdown
from presentation.commons.serializers import (
    LocalisationSerializer,
    OrganismeSerializer,
    validate_country_code,
)

LEGIFRANCE_HOSTS = frozenset({"legifrance.gouv.fr", "www.legifrance.gouv.fr"})

ISO_639_1_CODES = frozenset(
    language.alpha_2.upper()
    for language in pycountry.languages
    if hasattr(language, "alpha_2")
)
LANGUAGE_CODES = ISO_639_1_CODES | {FRENCH_SIGN_LANGUAGE_CODE}
MAX_SPECIALISATIONS_PER_OFFER = 20
MAX_SPECIALISATION_LENGTH = 255
MAX_DIPLOMA_LENGTH = 255
DEPRECATED_JOB_VACANCIES = {
    "OUI": JobVacancyStatus.VACANT,
    "NON": JobVacancyStatus.SUSCEPTIBLE_VACANT,
}
DEPRECATED_JOB_VACANCIES_END = datetime(2027, 7, 1, tzinfo=ZoneInfo("Europe/Paris"))
INVALID_LANGUAGE_CODE = (
    "Code de langue invalide, un code ISO 639-1 sur 2 lettres (ex. EN) "
    "ou FSL pour la langue des signes française est attendu."
)
DUPLICATE_LANGUAGE = "Chaque langue ne peut être citée qu'une fois."
INVALID_SIRET = "SIRET invalide : 14 chiffres avec une clé de contrôle valide attendus."
MISSING_SIRET = "SIRET obligatoire : retrouvez-le avec `GET /api/v1/organismes`."
UNKNOWN_SIRET = (
    "Aucun organisme avec ce SIRET : retrouvez-le avec `GET /api/v1/organismes`."
)
SIRET_WITH_TALENTSOFT_ORGANISME = (
    "SIRET à laisser vide pour une offre rattachée à un organisme Talentsoft."
)


def _parse_enum_list(value, enum_cls, error_label, excluded=frozenset()):
    if not value:
        return None

    allowed = {e.name for e in enum_cls if e not in excluded}
    requested = [part.strip() for part in value.split(",") if part.strip()]
    invalid = [part for part in requested if part not in allowed]
    if invalid:
        raise serializers.ValidationError(
            "Valeurs de {} invalides : {}. Valeurs autorisées : {}.".format(
                error_label, ", ".join(invalid), ", ".join(sorted(allowed))
            )
        )

    return [enum_cls[part] for part in requested]


class _CommaSeparatedEnumField(serializers.MultipleChoiceField):
    def __init__(self, enum_cls, error_label, excluded=frozenset(), **kwargs):
        self.enum_cls = enum_cls
        self.error_label = error_label
        self.excluded = excluded
        choices = [(e.name, e.value) for e in enum_cls if e not in excluded]
        kwargs.setdefault("default", None)
        super().__init__(choices=choices, **kwargs)

    def to_internal_value(self, data):
        if isinstance(data, (list, tuple)):
            data = ",".join(data)
        return _parse_enum_list(data, self.enum_cls, self.error_label, self.excluded)


COUNTRY_CODES = frozenset(COUNTRY_NAMES)
REGION_NAMES = {code: Region.NAMES.get(code, code) for code in Region.VALID_CODES}
DEPARTMENT_NAMES = {
    code: Department.NAMES.get(code, code) for code in Department.VALID_CODES
}
DOMAIN_NAMES = {e.value: e.label for e in DomaineFonctionnel}


def _parse_code_list(value, valid_codes, error_label):
    if not value:
        return None

    requested = [part.strip().upper() for part in value.split(",") if part.strip()]
    invalid = [part for part in requested if part not in valid_codes]
    if invalid:
        raise serializers.ValidationError(
            "Valeurs de {} invalides : {}.".format(error_label, ", ".join(invalid))
        )

    return requested


class _CommaSeparatedCodeField(serializers.MultipleChoiceField):
    def __init__(self, code_labels, error_label, to_value_object, **kwargs):
        self.valid_codes = frozenset(code_labels)
        self.error_label = error_label
        self.to_value_object = to_value_object
        kwargs.setdefault("default", None)
        choices = sorted(code_labels.items(), key=lambda item: item[0])
        super().__init__(choices=choices, **kwargs)

    def to_internal_value(self, data):
        if isinstance(data, (list, tuple)):
            data = ",".join(data)
        codes = _parse_code_list(data, self.valid_codes, self.error_label)
        return [self.to_value_object(code) for code in codes] if codes else None


class ValidationErrorSerializer(GenericErrorSerializer):
    row = serializers.IntegerField()


class NoValidRowsErrorSerializer(GenericErrorSerializer):
    validation_errors = ValidationErrorSerializer(many=True)


class ConcoursUploadResponseSerializer(serializers.Serializer):
    status = serializers.CharField()
    message = serializers.CharField()
    total_rows = serializers.IntegerField()
    valid_rows = serializers.IntegerField()
    invalid_rows = serializers.IntegerField()
    created = serializers.IntegerField()
    updated = serializers.IntegerField()
    validation_errors = ValidationErrorSerializer(many=True, allow_null=True)


class ListOffersFiltersSerializer(serializers.Serializer):
    actif = serializers.BooleanField(default=True, source="active")
    categorie = _CommaSeparatedEnumField(
        Category,
        "catégorie",
        excluded={Category.HORS_CATEGORIE},
        help_text="Valeurs séparées par une virgule (ex. `A,B`).",
        source="category",
    )
    versant = _CommaSeparatedEnumField(
        Verse,
        "versant",
        help_text="Valeurs séparées par une virgule (ex. `FPE,FPT`).",
        source="verse",
    )
    nature_offre = _CommaSeparatedEnumField(
        OfferNature,
        "nature de l'offre",
        help_text="Valeurs séparées par une virgule (ex. `TITULAIRE_CONTRACTUEL`).",
        source="offer_nature",
    )
    niveau_experience = _CommaSeparatedEnumField(
        ExperienceLevel,
        "niveau d'expérience",
        help_text="Valeurs séparées par une virgule (ex. `DEBUTANT,EXPERT`).",
        source="experience_level",
    )
    management = _CommaSeparatedEnumField(
        Management,
        "management",
        help_text="Valeurs séparées par une virgule (ex. `SANS,AVEC`).",
    )
    lieu_de_travail = _CommaSeparatedEnumField(
        WorkingPlace,
        "lieu de travail",
        help_text="Valeurs séparées par une virgule (ex. `SUR_SITE,TELETRAVAIL`).",
        source="working_place",
    )
    region = _CommaSeparatedCodeField(
        REGION_NAMES,
        "région",
        lambda code: Region(code=code),
        help_text="Valeurs séparées par une virgule (ex. `11,84`).",
    )
    departement = _CommaSeparatedCodeField(
        DEPARTMENT_NAMES,
        "département",
        lambda code: Department(code=code),
        help_text="Valeurs séparées par une virgule (ex. `75,69`).",
        source="department",
    )
    pays = _CommaSeparatedCodeField(
        COUNTRY_NAMES,
        "pays",
        Country,
        help_text="Valeurs séparées par une virgule (ex. `FRA,BEL`).",
        source="country",
    )
    zone = _CommaSeparatedEnumField(
        GeographicalArea,
        "zone géographique",
        help_text="Valeurs séparées par une virgule (ex. `EUROPE,ASIE`).",
        source="area",
    )
    domaine = _CommaSeparatedCodeField(
        DOMAIN_NAMES,
        "domaine",
        lambda code: code,
        help_text="Valeurs séparées par une virgule (ex. `NUM,ACH`).",
        source="domain",
    )
    organisation = serializers.ListField(
        child=serializers.CharField(),
        required=False,
        default=None,
        source="organization",
        help_text=(
            "Filtre sur l'organisme Talentsoft (`entityCode`), en incluant tous "
            "ses organismes descendants. Répéter le paramètre pour filtrer sur "
            "plusieurs organismes (ex. `?organisation=ORG1&organisation=ORG2`)."
        ),
    )
    debut_publication = serializers.IntegerField(
        required=False,
        max_value=-1,
        default=None,
        source="published_within_days",
        help_text=(
            "Filtre sur la date de publication : nombre de jours négatif "
            "pour ne retourner que les offres publiées au cours des N "
            "derniers jours (ex. `-7` pour les offres publiées ces 7 "
            "derniers jours)."
        ),
    )
    latitude = serializers.FloatField(
        required=False,
        min_value=-90,
        max_value=90,
        default=None,
        help_text=(
            "Filtre géographique : latitude du point en degrés décimaux "
            "(à fournir avec `longitude` et `radius`)."
        ),
    )
    longitude = serializers.FloatField(
        required=False,
        min_value=-180,
        max_value=180,
        default=None,
        help_text=(
            "Filtre géographique : longitude du point en degrés décimaux "
            "(à fournir avec `latitude` et `radius`)."
        ),
    )
    radius = serializers.IntegerField(
        required=False,
        min_value=1,
        default=None,
        source="radius_km",
        help_text=(
            "Filtre géographique : rayon de recherche en kilomètres "
            "(à fournir avec `latitude` et `longitude`)."
        ),
    )
    mots_cles = serializers.CharField(
        required=False,
        default=None,
        allow_blank=False,
        source="keywords",
        help_text=(
            "Recherche plein texte (en français) sur le titre, l'intitulé "
            "long, la mission, le profil, l'organisme, l'employeur et les "
            "compléments de l'offre."
        ),
    )

    _GEO_FIELDS = ("latitude", "longitude", "radius_km")

    def validate(self, data):
        provided = [key for key in self._GEO_FIELDS if data.get(key) is not None]
        if provided and len(provided) != len(self._GEO_FIELDS):
            raise serializers.ValidationError(
                "Les paramètres latitude, longitude et radius doivent être "
                "fournis ensemble."
            )
        return data


class OfferSummariesQuerySerializer(serializers.Serializer):
    keywords = serializers.CharField(
        required=False,
        default=None,
        allow_blank=False,
        help_text=(
            "Recherche plein texte (en français) sur le titre, l'intitulé "
            "long, la mission, le profil, l'organisme, l'employeur et les "
            "compléments de l'offre."
        ),
    )
    start = serializers.IntegerField(required=False, min_value=0, default=0)
    count = serializers.IntegerField(
        required=False, min_value=1, max_value=1_000, default=100
    )
    category = _CommaSeparatedEnumField(
        Category, "catégorie", excluded={Category.HORS_CATEGORIE}
    )
    verse = _CommaSeparatedEnumField(Verse, "versant")
    contractType = _CommaSeparatedEnumField(
        OfferNature, "type de contrat", source="offer_nature"
    )
    experienceLevel = _CommaSeparatedEnumField(
        ExperienceLevel, "niveau d'expérience", source="experience_level"
    )
    management = _CommaSeparatedEnumField(Management, "management")
    workingPlace = _CommaSeparatedEnumField(
        WorkingPlace, "lieu de travail", source="working_place"
    )
    region = _CommaSeparatedCodeField(
        REGION_NAMES, "région", lambda code: Region(code=code)
    )
    department = _CommaSeparatedCodeField(
        DEPARTMENT_NAMES, "département", lambda code: Department(code=code)
    )
    country = _CommaSeparatedCodeField(COUNTRY_NAMES, "pays", Country)
    area = _CommaSeparatedEnumField(GeographicalArea, "zone géographique")
    domain = _CommaSeparatedCodeField(DOMAIN_NAMES, "domaine", lambda code: code)
    organization = serializers.ListField(
        child=serializers.CharField(),
        required=False,
        default=None,
        help_text=(
            "Filtre sur l'organisme Talentsoft (`entityCode`), en incluant tous "
            "ses organismes descendants. Répéter le paramètre pour filtrer sur "
            "plusieurs organismes (ex. `?organization=ORG1&organization=ORG2`)."
        ),
    )
    publicationDate = serializers.IntegerField(
        required=False,
        max_value=-1,
        default=None,
        source="published_within_days",
        help_text=(
            "Filtre sur la date de publication : nombre de jours négatif "
            "pour ne retourner que les offres publiées au cours des N "
            "derniers jours (ex. `-7` pour les offres publiées ces 7 "
            "derniers jours)."
        ),
    )
    latitude = serializers.FloatField(
        required=False,
        min_value=-90,
        max_value=90,
        default=None,
        help_text=(
            "Filtre géographique : latitude du point en degrés décimaux "
            "(à fournir avec `longitude` et `radius`)."
        ),
    )
    longitude = serializers.FloatField(
        required=False,
        min_value=-180,
        max_value=180,
        default=None,
        help_text=(
            "Filtre géographique : longitude du point en degrés décimaux "
            "(à fournir avec `latitude` et `radius`)."
        ),
    )
    radius = serializers.IntegerField(
        required=False,
        min_value=1,
        default=None,
        source="radius_km",
        help_text=(
            "Filtre géographique : rayon de recherche en kilomètres "
            "(à fournir avec `latitude` et `longitude`)."
        ),
    )

    _GEO_FIELDS = ("latitude", "longitude", "radius_km")

    def validate(self, data):
        provided = [key for key in self._GEO_FIELDS if data.get(key) is not None]
        if provided and len(provided) != len(self._GEO_FIELDS):
            raise serializers.ValidationError(
                "Les paramètres latitude, longitude et radius doivent être "
                "fournis ensemble."
            )

        return data


class OfferDetailQuerySerializer(serializers.Serializer):
    reference = serializers.CharField(
        required=True,
        allow_blank=False,
        help_text="La référence de l'offre.",
    )


@extend_schema_field(
    {"oneOf": [{"type": "integer"}, {"type": "string"}], "nullable": True}
)
class FakeTsParentCodeField(serializers.Field):
    """Talentsoft's integer `code` of the parent, or, for places whose `code`
    is null, the parent's `clientCode`."""

    def to_representation(self, value: int | str) -> int | str:
        return value


class FakeTsCodedObjectSerializer(serializers.Serializer):
    code = serializers.IntegerField(allow_null=True)
    clientCode = serializers.CharField()
    label = serializers.CharField()
    active = serializers.BooleanField()
    parentCode = FakeTsParentCodeField(allow_null=True)
    type = serializers.CharField()
    parentType = serializers.CharField(allow_blank=True)
    hasChildren = serializers.BooleanField()


class FakeTsGeolocationSerializer(serializers.Serializer):
    latitude = serializers.FloatField()
    longitude = serializers.FloatField()


class FakeTsOfferSummarySerializer(serializers.Serializer):
    reference = serializers.CharField()
    isTopOffer = serializers.BooleanField()
    title = serializers.CharField()
    location = serializers.CharField(allow_null=True)
    modificationDate = serializers.CharField()
    contractType = FakeTsCodedObjectSerializer(allow_null=True)
    offerFamilyCategory = FakeTsCodedObjectSerializer(allow_null=True)
    organisationName = serializers.CharField()
    organisationDescription = serializers.CharField(allow_null=True)
    organisationLogoUrl = serializers.CharField(allow_null=True)
    contractDuration = serializers.CharField(allow_null=True)
    contractTypeCountry = serializers.CharField(allow_null=True)
    description1 = serializers.CharField()
    description2 = serializers.CharField()
    description1Formatted = serializers.CharField(allow_null=True)
    description2Formatted = serializers.CharField(allow_null=True)
    salaryRange = FakeTsCodedObjectSerializer(
        allow_null=True,
        help_text="Versant : `clientCode` = valeur de `identification.versant`, "
        "`label` = son libellé.",
    )
    geographicalLocation = serializers.ListField(child=serializers.DictField())
    country = FakeTsCodedObjectSerializer(many=True)
    region = FakeTsCodedObjectSerializer(many=True)
    department = FakeTsCodedObjectSerializer(many=True)
    latitude = serializers.FloatField(allow_null=True)
    longitude = serializers.FloatField(allow_null=True)
    professionalCategory = FakeTsCodedObjectSerializer(allow_null=True)
    _links = serializers.ListField(child=serializers.DictField(), label="_links")
    offerUrl = serializers.CharField(allow_null=True)
    _format = serializers.CharField(allow_null=True, label="_format")
    _metadata = serializers.DictField(allow_null=True, label="_metadata")
    urlRedirectionEmployee = serializers.CharField(allow_null=True)
    urlRedirectionApplicant = serializers.CharField(allow_null=True)
    startPublicationDate = serializers.CharField()
    beginningDate = serializers.CharField(allow_null=True)
    locations = serializers.ListField(child=serializers.DictField())


class FakeTsOrganisationSerializer(serializers.Serializer):
    entityCode = serializers.CharField(required=False)
    name = serializers.CharField(required=False)
    description = serializers.CharField(required=False, allow_null=True)
    url = serializers.CharField(required=False, allow_null=True)
    phoneNumber = serializers.CharField(required=False, allow_null=True)
    postCode = serializers.CharField(required=False, allow_null=True)
    geolocation = FakeTsGeolocationSerializer(required=False, allow_null=True)
    parentName = serializers.CharField(required=False, allow_null=True)
    logoUrl = serializers.CharField(required=False, allow_null=True)
    maxDelayForConsent = serializers.IntegerField(required=False, allow_null=True)
    retentionPeriod = serializers.IntegerField(required=False, allow_null=True)
    generalConditions = serializers.CharField(required=False, allow_null=True)
    personalDataConsent = serializers.CharField(required=False, allow_null=True)

    def to_representation(self, instance):
        if not instance:
            return {}
        return super().to_representation(instance)


class FakeTsTalentsoftOrganismeSerializer(serializers.Serializer):
    entityCode = serializers.CharField(source="entity_code")
    name = serializers.CharField()
    description = serializers.CharField(allow_null=True)
    url = serializers.CharField(allow_null=True)
    phoneNumber = serializers.CharField(source="phone_number", allow_null=True)
    postCode = serializers.CharField(source="post_code", allow_null=True)
    geolocation = serializers.SerializerMethodField()
    parentName = serializers.CharField(source="parent_name", allow_null=True)
    logoUrl = serializers.CharField(source="logo_url", allow_null=True)
    maxDelayForConsent = serializers.IntegerField(
        source="max_delay_for_consent", allow_null=True
    )
    retentionPeriod = serializers.IntegerField(
        source="retention_period", allow_null=True
    )
    generalConditions = serializers.CharField(
        source="general_conditions", allow_null=True
    )
    personalDataConsent = serializers.CharField(
        source="personal_data_consent", allow_null=True
    )

    @extend_schema_field(FakeTsGeolocationSerializer(allow_null=True))
    def get_geolocation(self, organisme: TalentsoftOrganismeModel) -> dict | None:
        if organisme.latitude is None or organisme.longitude is None:
            return None
        return {"latitude": organisme.latitude, "longitude": organisme.longitude}


class FakeTsLanguageSerializer(serializers.Serializer):
    languageName = FakeTsCodedObjectSerializer()
    languageLevel = FakeTsCodedObjectSerializer()


class FakeTsDynamicFieldSerializer(serializers.Serializer):
    date1 = serializers.CharField(allow_null=True)
    shortText1 = serializers.CharField(allow_null=True)
    shortText2 = serializers.CharField(allow_null=True)
    shortText3 = serializers.CharField(allow_null=True)
    longText1 = serializers.CharField(allow_null=True)
    longText2 = serializers.CharField(allow_null=True)
    longText3 = serializers.CharField(allow_null=True)
    longText1Formatted = serializers.CharField(allow_null=True)
    longText2Formatted = serializers.CharField(allow_null=True)
    longText3Formatted = serializers.CharField(allow_null=True)
    customCodeTable1 = FakeTsCodedObjectSerializer(allow_null=True)
    customCodeTable2 = FakeTsCodedObjectSerializer(allow_null=True)
    customCodeTable3 = FakeTsCodedObjectSerializer(allow_null=True)


class FakeTsOfferFieldsSerializer(FakeTsDynamicFieldSerializer):
    customCodeTable2 = FakeTsCodedObjectSerializer(
        allow_null=True,
        help_text="Type de contrat : `clientCode` = valeur de `type_contrat`, "
        "`label` = son libellé.",
    )


class FakeTsDescriptionFieldsSerializer(FakeTsDynamicFieldSerializer):
    customCodeTable1 = FakeTsCodedObjectSerializer(
        allow_null=True,
        help_text="Catégorie principale : `clientCode` = première valeur de "
        "`categories`, `label` = son libellé.",
    )
    customCodeTable3 = FakeTsCodedObjectSerializer(
        allow_null=True,
        help_text="Temps de travail : `clientCode` = valeur de "
        "`conditions.temps_travail`, `label` = son libellé. `null` si "
        "`NON_DEFINI`.",
    )


class FakeTsOfferCustomBlock1Serializer(FakeTsDynamicFieldSerializer):
    customCodeTable1 = FakeTsCodedObjectSerializer(
        allow_null=True,
        help_text="Management : `clientCode` = valeur de `conditions.management`, "
        "`label` = son libellé.",
    )
    customCodeTable2 = FakeTsCodedObjectSerializer(
        allow_null=True,
        help_text="Lieu de travail : `clientCode` = valeur de "
        "`conditions.lieu_de_travail`, `label` = son libellé. `null` si "
        "`NON_DEFINI`.",
    )
    customCodeTable3 = FakeTsCodedObjectSerializer(
        allow_null=True,
        help_text="Diplôme exigé, type « Diplômes d'Etat » : `label` = "
        "`criteres.diplome`, `clientCode` = son code Talentsoft s'il est l'un "
        "des 26 diplômes d'État de ce référentiel, sinon chaîne vide. `null` "
        "si `criteres.diplome` est vide.",
    )


class FakeTsApplicantCriteriaSerializer(FakeTsDynamicFieldSerializer):
    customCodeTable1 = FakeTsCodedObjectSerializer(
        allow_null=True,
        help_text="Documents à transmettre. `null` si l'offre n'en demande aucun "
        "ou si la combinaison n'existe pas dans le référentiel Talentsoft.",
    )


class FakeTsCustomFieldsSerializer(serializers.Serializer):
    offer = FakeTsOfferFieldsSerializer()
    description = FakeTsDescriptionFieldsSerializer()
    applicantCriteria = FakeTsApplicantCriteriaSerializer()
    location = FakeTsDynamicFieldSerializer()
    offerCustomBlock1 = FakeTsOfferCustomBlock1Serializer()
    origin = FakeTsDynamicFieldSerializer()


class FakeTsOfferDetailSerializer(FakeTsOfferSummarySerializer):
    applicationUrl = serializers.CharField(allow_null=True)
    endPublicationDate = serializers.CharField(allow_null=True)
    isAnonymousOrganisation = serializers.BooleanField()
    organisation = FakeTsOrganisationSerializer()
    operationalManager = serializers.CharField(allow_null=True)
    educationLevel = FakeTsCodedObjectSerializer(allow_null=True)
    diploma = FakeTsCodedObjectSerializer(
        allow_null=True,
        help_text="Toujours `null`, comme dans Talentsoft : le diplôme d'État "
        "est dans `customFields.offerCustomBlock1.customCodeTable3`.",
    )
    experienceLevel = FakeTsCodedObjectSerializer(allow_null=True)
    languages = FakeTsLanguageSerializer(many=True)
    specialisations = FakeTsCodedObjectSerializer(many=True)
    applicationQuestions = serializers.ListField(child=serializers.DictField())
    attachedFilesUrls = serializers.ListField(child=serializers.CharField())
    geolocation = FakeTsGeolocationSerializer(allow_null=True)
    customFields = FakeTsCustomFieldsSerializer()


MAX_LOCALISATIONS_PER_OFFER = 50
DEFAULT_POSITIONS_PER_OFFER = 1
MAX_POSITIONS_PER_OFFER = 10

INVALID_APPLICATION_URL = "Saisissez une URL http ou https valide."
DUPLICATE_CATEGORY = "Une même catégorie ne peut figurer qu'une fois."
MULTIPLE_CATEGORIES_NOT_ALLOWED = (
    "Une seule catégorie est autorisée par offre pour cette source."
)

_OPTIONAL_HELP_TEXT = "Facultatif : omis ou `null` s'il n'y a pas de valeur."


class LocalisationInputSerializer(LocalisationSerializer):
    zone_geographique = serializers.ChoiceField(
        choices=[(c.value, c.name) for c in GeographicalArea],
        help_text="Zone géographique du lieu : `AF` (Afrique), `EU` (Europe), "
        "`AS` (Asie), `AM` (Amérique), `OC` (Océanie), `AN` (Antarctique), "
        "`MO` (Moyen-Orient et Afrique du Nord).",
    )
    pays = serializers.CharField(
        max_length=3,
        min_length=3,
        help_text="Code pays ISO 3166-1 alpha-3, en majuscules (ex. `FRA`). Pour "
        "`FRA`, `region` et `departement` sont obligatoires ; pour un autre pays, "
        "ils valent `null`. L'outre-mer est en `FRA`, avec son département : région "
        "`DOM` pour les départements d'outre-mer (ex. `971` pour la Guadeloupe), "
        "`TOM` pour les collectivités d'outre-mer (ex. `988` pour la "
        "Nouvelle-Calédonie). Une offre dont le `pays` est le code ISO de l'un de "
        "ces territoires est rejetée : `GLP`, `MTQ`, `GUF`, `REU`, `MYT`, `SPM`, "
        "`BLM`, `MAF`, `WLF`, `PYF`, `NCL`. `DOM` désigne la République "
        "dominicaine, et `ATF` (Terres australes et antarctiques françaises) reste "
        "accepté comme pays.",
    )
    region = serializers.ChoiceField(
        choices=sorted(Region.VALID_CODES, key=lambda x: x),
        allow_null=True,
        help_text=(
            "Code INSEE de la région, `DOM` ou `TOM`. Le département doit "
            "appartenir à cette région : `DOM` avec un département d'outre-mer, "
            "`TOM` avec une collectivité d'outre-mer. `null` hors de France."
        ),
    )
    departement = serializers.ChoiceField(
        choices=sorted(Department.VALID_CODES, key=lambda x: x),
        allow_null=True,
        help_text="Code officiel du département (`01` à `95`, `2A`, `2B`, `971` "
        "à `978`, `986` à `988`, `SPM`, `WLF`), qui doit appartenir à `region`. "
        "`null` hors de France.",
    )
    localisation_label = serializers.CharField(
        max_length=500,
        required=False,
        allow_null=True,
        allow_blank=True,
        help_text="Libellé du lieu, affiché aux candidats (ex. ville et adresse). "
        f"{_OPTIONAL_HELP_TEXT}",
    )
    latitude = serializers.FloatField(
        allow_null=True,
        required=False,
        min_value=-90,
        max_value=90,
        help_text="Latitude du lieu, en degrés décimaux (WGS 84). Facultative.",
    )
    longitude = serializers.FloatField(
        allow_null=True,
        required=False,
        min_value=-180,
        max_value=180,
        help_text="Longitude du lieu, en degrés décimaux (WGS 84). Facultative.",
    )

    def validate_pays(self, value: str) -> str:
        value = super().validate_pays(value)
        territory = overseas_territory_for_country(value)
        if territory is not None:
            region = overseas_region_for_department(territory.department)
            raise serializers.ValidationError(
                f"{territory.name} : renseigner `pays` = `FRA`, "
                f"`region` = `{region}`, `departement` = `{territory.department}`."
            )
        return value

    def validate(self, data):
        _validate_subdivision_matches_country(data, "une offre localisée")
        if data.get("region") and data.get("departement"):
            region = Region(code=data["region"])
            department = Department(code=data["departement"])
            if not department_belongs_to_region(department, region):
                raise serializers.ValidationError(
                    f"Le département {_code_and_name(department)} "
                    f"n'appartient pas à la région {_code_and_name(region)}."
                )
        return data


def _validate_subdivision_matches_country(data: dict, subject: str) -> None:
    # Mirrors the Localisation invariant, so that callers get a French message
    # in `errors` instead of the value object's error.
    has_subdivision = (bool(data.get("region")), bool(data.get("departement")))
    if data.get("pays") == "FRA" and has_subdivision != (True, True):
        raise serializers.ValidationError(
            f"La région et le département sont obligatoires pour {subject} en France."
        )
    if data.get("pays") != "FRA" and has_subdivision != (False, False):
        raise serializers.ValidationError(
            "La région et le département doivent être vides "
            f"pour {subject} hors de France."
        )


def _code_and_name(value: Region | Department) -> str:
    if value.name == value.code:
        return value.code
    return f"{value.code} ({value.name})"


CONTACT_ROLES = ["principal", "autre"]


class ContactSerializer(serializers.Serializer):
    role = serializers.ChoiceField(choices=CONTACT_ROLES)
    texte = serializers.CharField()
    emails = serializers.ListField(child=serializers.EmailField())


class ProfessionResponseSerializer(serializers.Serializer):
    referentiel = serializers.CharField(
        source="job_family_referential", allow_null=True
    )
    domaine = serializers.CharField(source="functional_area_code", allow_null=True)
    metier = serializers.CharField(source="code_emploi_csp", allow_null=True)
    metier_libelle = serializers.CharField(allow_null=True)


class OfferDetailResponseSerializer(serializers.Serializer):
    reference = serializers.CharField()
    source_id = serializers.UUIDField()
    titre = serializers.CharField(source="title")
    titre_long = serializers.CharField(source="long_title", allow_null=True)
    organisation = serializers.CharField(source="organization")
    organisation_siret = serializers.CharField(allow_null=True)
    employeur = serializers.CharField(source="employer", allow_null=True)
    profil = serializers.CharField(source="profile")
    mission = serializers.CharField()
    complements = serializers.CharField(allow_null=True)
    conditions_exercice = serializers.CharField(
        source="exercise_conditions", allow_null=True
    )
    descriptif_service = serializers.CharField(
        source="service_description", allow_null=True
    )
    versant = serializers.CharField(source="verse", allow_null=True)
    categories = serializers.ListField(child=serializers.CharField())
    nature_offre = serializers.CharField(source="offer_nature", allow_null=True)
    type_contrat = serializers.SerializerMethodField()
    vacance_poste = serializers.CharField(source="job_vacancy", allow_null=True)
    nombre_postes = serializers.IntegerField(source="position_count")
    profession = ProfessionResponseSerializer(source="*")
    url_offre = serializers.CharField(source="offer_url", allow_null=True)
    url_candidature = serializers.CharField(source="application_url", allow_null=True)
    email_candidature = serializers.EmailField(
        source="application_email", allow_null=True
    )
    gestion_ats = serializers.BooleanField(source="managed_ats")
    localisation = serializers.SerializerMethodField()
    criteres = serializers.SerializerMethodField()
    conditions = serializers.DictField(allow_null=True)
    contacts = ContactSerializer(many=True, allow_null=True)
    debut_publication = serializers.DateTimeField(source="publication_date")
    fin_publication = serializers.DateTimeField(
        source="end_publication_date", allow_null=True
    )
    debut_contrat = serializers.DateTimeField(source="beginning_date", allow_null=True)
    fin_candidature = serializers.DateTimeField(
        source="application_deadline", allow_null=True
    )
    debut_vacance_poste = serializers.DateTimeField(
        source="job_vacancy_date", allow_null=True
    )
    date_archivage = serializers.DateTimeField(source="archived_at", allow_null=True)
    date_creation = serializers.DateTimeField(source="created_at")
    date_mise_a_jour = serializers.DateTimeField(source="updated_at")

    @extend_schema_field(LocalisationSerializer(many=True))
    def get_localisation(self, obj):
        return [
            {
                "zone_geographique": loc.area,
                "pays": loc.country,
                "region": loc.region,
                "departement": loc.department,
                "localisation_label": loc.label or None,
                "latitude": loc.latitude,
                "longitude": loc.longitude,
            }
            for loc in obj.localisations.all()
        ]

    @extend_schema_field(serializers.CharField(allow_null=True))
    def get_type_contrat(self, obj):
        return ContractKind[obj.contract_kind].value if obj.contract_kind else None

    @extend_schema_field(serializers.DictField(allow_null=True))
    def get_criteres(self, obj):
        criteria = OfferCriteria.from_dict(obj.criteria)
        return criteria.to_dict() if criteria else None


class ListOffersResponseSerializer(OfferDetailResponseSerializer):
    contacts = None  # type: ignore[assignment]
    email_candidature = None

    def get_fields(self):
        mask = self.context.get("fields_mask")
        fields = {
            name: field
            for name, field in super().get_fields().items()
            if mask is None or name in mask
        }
        for field in fields.values():
            field.required = False
            field.read_only = False
        return fields

    def to_representation(self, instance):
        data = super().to_representation(instance)
        mask = self.context.get("fields_mask")
        return data if mask is None else apply_fields_mask(data, mask)


class ListOffersErrorSerializer(serializers.Serializer):
    error = serializers.CharField


class ApiKeyErrorSerializer(serializers.Serializer):
    detail = serializers.CharField()


class SourceSerializer(serializers.ModelSerializer):
    class Meta:
        model = SourceModel
        fields = [
            "source_id",
            "slug",
            "type",
            "client_id_front",
            "client_id_back",
            "base_url_front",
            "base_url_back",
        ]


class ArchiveOfferRequestSerializer(serializers.Serializer):
    reference = serializers.CharField()
    source_id = serializers.UUIDField()


class ArchiveOfferSuccessSerializer(serializers.Serializer):
    statut = serializers.CharField()


class ListMetiersResponseSerializer(serializers.Serializer):
    libelle = serializers.CharField(source="libelle_long")
    description = serializers.CharField(source="definition_synthetique")
    domaine_fonctionnel_code = serializers.CharField()
    versants = serializers.ListField(child=serializers.CharField())
    activites = serializers.ListField(child=serializers.CharField(), allow_null=True)
    conditions_particulieres = serializers.ListField(
        child=serializers.CharField(), allow_null=True
    )
    code_emploi_csp = serializers.CharField(
        source="offer_family_code",
        help_text="Code CSP du RMFP, à renseigner dans `profession.metier` de "
        "l'API d'ingestion d'offres. Plusieurs métiers peuvent partager le même "
        "code. Toujours renseigné.",
    )
    libelle_emploi_csp = serializers.CharField(
        source="emploi_reference.label",
        allow_null=True,
        help_text="Libellé de l'emploi de référence du `code_emploi_csp`, commun "
        "à tous les métiers de ce code. `null` si l'emploi de référence n'est pas "
        "encore connu.",
    )
    actif = serializers.BooleanField(
        source="is_active",
        help_text="`true` si le métier est actif, `false` s'il est archivé.",
    )
    referentiel = serializers.CharField(
        source="job_family_referential",
        help_text="Référentiel du `code_emploi_csp` (`RMFPv2`), à renseigner dans "
        "`profession.referentiel` de l'API d'ingestion d'offres.",
    )


class ListMetiersFiltersSerializer(serializers.Serializer):
    domaine = _CommaSeparatedCodeField(
        DOMAIN_NAMES,
        "domaine",
        lambda code: code,
        help_text="Valeurs séparées par une virgule (ex. `JUS,CTL`).",
        source="domains",
    )
    code_emploi_csp = serializers.CharField(
        default=None,
        help_text="Valeurs séparées par une virgule (ex. `ERJUS008,ERNUM001`).",
        source="codes",
    )
    actif = serializers.BooleanField(
        allow_null=True,
        default=None,
        help_text="`true` pour les seuls métiers actifs, `false` pour les seuls "
        "métiers archivés. Absent, renvoie les deux.",
        source="active",
    )
    versant = serializers.ChoiceField(
        choices=[verse.value for verse in Verse],
        default=None,
        help_text="Métiers ouverts à ce versant de la fonction publique.",
        error_messages={
            "invalid_choice": "« {input} » n'est pas un versant valide. Une seule "
            "valeur parmi : FPE, FPT, FPH."
        },
    )

    def validate_code_emploi_csp(self, value: str | None) -> list[str] | None:
        return [
            code.strip() for code in (value or "").split(",") if code.strip()
        ] or None


_GUIDE_API_URL = "/pages/guide_api"
_DATE_HELP_TEXT = (
    "Format ISO 8601 avec l'heure (ex. `2026-11-05T00:00:00Z`) ; sans fuseau "
    "horaire, l'heure est lue en UTC."
)


class IdentityInputSerializer(serializers.Serializer):
    reference = serializers.CharField(
        max_length=100,
        help_text="Référence de l'offre, unique par source. La valeur `auto` "
        "demande à CSPLab de générer une référence au format CSP-AAAA-NNNNNN : elle "
        "crée toujours une nouvelle offre. Une référence au format CSP-AAAA-NNNNNN "
        "n'est acceptée que si elle désigne une offre existante de la source.",
    )
    versant = serializers.ChoiceField(
        choices=[v.value for v in Verse],
        help_text="Versant de la fonction publique : `FPE` (État), `FPT` "
        "(territoriale), `FPH` (hospitalière).",
    )


class OrganismeInputSerializer(OrganismeSerializer):
    nom = serializers.CharField(
        max_length=500,
        help_text="Nom de l'organisme. Reprendre de préférence le `nom` renvoyé par "
        "`GET /api/v1/organismes`.",
    )
    siret = serializers.CharField(
        max_length=14,
        allow_null=True,
        allow_blank=True,
        help_text="SIRET de l'organisme, à retrouver avec `GET /api/v1/organismes` "
        "(filtres `nom` et `siret`). L'offre est rattachée à cet organisme : un "
        "SIRET vide, `null`, invalide ou qui ne correspond à aucun organisme est "
        "refusé.",
    )
    talentsoft_organisme_entity_code = serializers.CharField(
        max_length=50,
        required=False,
        allow_null=True,
        allow_blank=True,
        help_text="Ne doit être renseigné que par le service ingestion de CSPLab : "
        f"refusé pour une authentification par JWT. {_OPTIONAL_HELP_TEXT}",
    )

    def validate_talentsoft_organisme_entity_code(self, value):
        if not value:
            return value
        if not self.context.get("allow_talentsoft_organisme", False):
            raise serializers.ValidationError(
                "Champ réservé au service ingestion de CSPLab."
            )
        if not self._offer_organismes().talentsoft_organisme_exists(value):
            raise serializers.ValidationError(
                f"Organisme Talentsoft inconnu : {value}."
            )
        return value

    def validate_siret(self, value):
        if not value:
            return value
        try:
            SIRET(code=value)
        except ValueError as e:
            raise serializers.ValidationError(INVALID_SIRET) from e
        return value

    def validate(self, data):
        siret = data.get("siret")
        if siret and data.get("talentsoft_organisme_entity_code"):
            raise serializers.ValidationError(
                {"siret": [SIRET_WITH_TALENTSOFT_ORGANISME]}
            )
        if not siret:
            # Talentsoft provides no SIRET: the ingestion service, the only one
            # allowed to send a Talentsoft organisme, identifies it instead.
            if not data.get("talentsoft_organisme_entity_code"):
                raise serializers.ValidationError({"siret": [MISSING_SIRET]})
            return data
        organisme_id = self._offer_organismes().organisme_id(siret)
        if organisme_id is None:
            raise serializers.ValidationError({"siret": [UNKNOWN_SIRET]})
        return {**data, "organisme_id": organisme_id}

    def _offer_organismes(self) -> OfferOrganismes:
        return self.context.get("offer_organismes") or OfferOrganismes()


class ProfessionInputSerializer(serializers.Serializer):
    referentiel = serializers.ChoiceField(
        choices=[e.value for e in JobFamilyReferential],
        default=JobFamilyReferential.RMFPV2.value,
        allow_null=True,
        help_text="Référentiel des métiers utilisé pour `domaine` et `metier` : "
        "le Répertoire des métiers de la fonction publique (RMFP). Facultatif : "
        f"omis ou `null`, il vaut `{JobFamilyReferential.RMFPV2.value}`.",
    )
    domaine = serializers.CharField(
        max_length=3,
        required=False,
        allow_null=True,
        help_text="Code domaine fonctionnel RMFP, vérifié uniquement si "
        f"referentiel={JobFamilyReferential.RMFPV2.value}. Omis ou `null`, il est "
        "déduit du métier ; renseigné, il doit correspondre au domaine du métier. "
        "Obligatoire si le code métier relève de plusieurs domaines "
        "(ex. `ERJUS008`, `ERTRA007`). Valeurs possibles : "
        + ", ".join(f"{e.value} ({e.label})" for e in DomaineFonctionnel)
        + ".",
    )
    metier = serializers.CharField(
        max_length=8,
        help_text="Code métier, vérifié uniquement si "
        f"referentiel={JobFamilyReferential.RMFPV2.value} : valeur du champ "
        "`code_emploi_csp` d'un métier renvoyé par l'API `/api/v1/metiers` "
        "(exemple : `ERAMT001`). Un métier archivé reste accepté.",
    )
    code_emploi_local = serializers.CharField(
        max_length=50,
        required=False,
        allow_null=True,
        help_text="Code emploi propre à l'employeur ou au partenaire (nomenclature "
        f"locale), conservé tel quel. {_OPTIONAL_HELP_TEXT}",
    )

    def validate(self, data):
        if data.get("referentiel") is None:
            data["referentiel"] = JobFamilyReferential.RMFPV2.value
        if data["referentiel"] != JobFamilyReferential.RMFPV2.value:
            return data

        domaine = data.get("domaine")
        if domaine is not None and domaine not in {e.value for e in DomaineFonctionnel}:
            raise serializers.ValidationError(
                {"domaine": f"«\xa0{domaine}\xa0» n'est pas un choix valide."}
            )

        metier = data.get("metier")
        if (
            self.context.get("check_metier")
            and not list_metiers(codes=[metier]).exists()
        ):
            raise serializers.ValidationError(
                {"metier": f"Code métier inconnu : {metier}."}
            )

        domaines = get_metier_functional_areas(metier)
        if not domaines:
            return data

        domaines_libelle = ", ".join(sorted(domaines))
        if domaine is None:
            if len(domaines) > 1:
                raise serializers.ValidationError(
                    {
                        "domaine": f"Le métier {metier} relève de plusieurs "
                        f"domaines ({domaines_libelle}) : renseigner l'un d'eux."
                    }
                )
            data["domaine"] = domaines.pop()
        elif domaine not in domaines:
            raise serializers.ValidationError(
                {
                    "domaine": f"Le domaine {domaine} ne correspond pas au métier "
                    f"{metier} ({domaines_libelle})."
                }
            )

        return data


_MARKDOWN_HELP_TEXT = (
    "Markdown (CommonMark), syntaxe comprise dans la limite. Les balises HTML et "
    "les liens autres que http, https et mailto sont refusés."
)


def _markdown_help_text(description: str) -> str:
    return (
        f"{description} {_MARKDOWN_HELP_TEXT} Voir le [bloc « Description » du guide]"
        f"({_GUIDE_API_URL}#bloc-description-description-obligatoire)."
    )


def _validate_markdown(value: str) -> None:
    errors = forbidden_markdown(value)
    if errors:
        raise serializers.ValidationError(errors)


class DescriptionInputSerializer(serializers.Serializer):
    mission = serializers.CharField(
        max_length=10000,
        required=False,
        allow_null=True,
        allow_blank=True,
        help_text=_markdown_help_text(f"Missions du poste. {_OPTIONAL_HELP_TEXT}"),
        validators=[_validate_markdown],
    )
    profil = serializers.CharField(
        max_length=10000,
        required=False,
        allow_null=True,
        allow_blank=True,
        help_text=_markdown_help_text(f"Profil recherché. {_OPTIONAL_HELP_TEXT}"),
        validators=[_validate_markdown],
    )
    employeur = serializers.CharField(
        max_length=3000,
        required=False,
        allow_null=True,
        allow_blank=True,
        help_text=_markdown_help_text(
            f"Présentation de l'employeur. {_OPTIONAL_HELP_TEXT}"
        ),
        validators=[_validate_markdown],
    )
    complements = serializers.CharField(
        max_length=5000,
        required=False,
        allow_null=True,
        allow_blank=True,
        help_text=_markdown_help_text(
            f"Informations complémentaires. {_OPTIONAL_HELP_TEXT}"
        ),
        validators=[_validate_markdown],
    )
    conditions_exercice = serializers.CharField(
        max_length=10000,
        required=False,
        allow_null=True,
        allow_blank=True,
        help_text=_markdown_help_text(
            f"Conditions particulières d'exercice. {_OPTIONAL_HELP_TEXT}"
        ),
        validators=[_validate_markdown],
    )
    descriptif_service = serializers.CharField(
        max_length=10000,
        required=False,
        allow_null=True,
        allow_blank=True,
        help_text=_markdown_help_text(
            f"Description du service qui recrute. {_OPTIONAL_HELP_TEXT}"
        ),
        validators=[_validate_markdown],
    )


class LanguageInputSerializer(serializers.Serializer):
    iso_code = serializers.CharField(
        max_length=3,
        validators=[
            RegexValidator(
                r"^(?:[A-Za-z]{2}|[Ff][Ss][Ll])$", message=INVALID_LANGUAGE_CODE
            )
        ],
        help_text="Code de la langue sur 2 lettres, ISO 639-1 (ex. `EN`, `DE`). "
        "Seule exception : `FSL` (ISO 639-3) pour la langue des signes française, "
        "qui n'a pas de code ISO 639-1 ; c'est le seul code sur 3 lettres accepté. "
        "Enregistré en majuscules (`en` devient `EN`, `fsl` devient `FSL`).",
    )
    niveau = serializers.ChoiceField(
        choices=[(c.name, c.value) for c in LanguageLevel],
        help_text="Niveau attendu selon le cadre européen commun de référence "
        "pour les langues (CECRL), de `A1` à `C2`.",
    )

    def validate_iso_code(self, value):
        iso_code = value.upper()
        if iso_code not in LANGUAGE_CODES:
            raise serializers.ValidationError(INVALID_LANGUAGE_CODE)
        return iso_code


class DocumentListField(serializers.ListField):
    def __init__(self, label_prefix, **kwargs):
        super().__init__(
            child=serializers.ChoiceField(
                choices=[
                    (c.name, f"{label_prefix} : {c.value}") for c in RequiredDocument
                ]
            ),
            required=False,
            allow_null=True,
            **kwargs,
        )

    def to_internal_value(self, data):
        documents = super().to_internal_value(data)
        if len(documents) != len(set(documents)):
            raise serializers.ValidationError(
                "Chaque document ne peut être cité qu'une fois."
            )
        return documents


class CriteriaInputSerializer(serializers.Serializer):
    diplome_niveau = serializers.IntegerField(
        min_value=Diploma.MIN_DIPLOMA_LEVEL,
        max_value=Diploma.MAX_DIPLOMA_LEVEL,
        required=False,
        allow_null=True,
        help_text="Niveau de diplôme attendu, entier de "
        f"{Diploma.MIN_DIPLOMA_LEVEL} à {Diploma.MAX_DIPLOMA_LEVEL}. "
        f"{_OPTIONAL_HELP_TEXT}",
    )
    experience = serializers.ChoiceField(
        choices=[(c.name, c.value) for c in ExperienceLevel],
        required=False,
        allow_null=True,
        help_text=f"Niveau d'expérience attendu. {_OPTIONAL_HELP_TEXT}",
    )
    specialisations = serializers.ListField(
        child=serializers.CharField(max_length=MAX_SPECIALISATION_LENGTH),
        max_length=MAX_SPECIALISATIONS_PER_OFFER,
        required=False,
        allow_null=True,
        help_text="Spécialisations attendues, en libellés texte (ex. `Droit public`) "
        f"de {MAX_SPECIALISATION_LENGTH} caractères au plus. "
        f"Au plus {MAX_SPECIALISATIONS_PER_OFFER} "
        "spécialisations ; les doublons sont retirés, dans l'ordre reçu. "
        f"{_OPTIONAL_HELP_TEXT}",
    )
    diplome = serializers.CharField(
        max_length=MAX_DIPLOMA_LENGTH,
        required=False,
        allow_null=True,
        help_text="Diplôme exigé, en texte libre, "
        f"de {MAX_DIPLOMA_LENGTH} caractères au plus. {_OPTIONAL_HELP_TEXT} "
        "Indiquez de préférence l'un des "
        "libellés du référentiel des diplômes d'État, à l'identique. Liste "
        "indicative, toute autre valeur reste acceptée :\n\n"
        + "\n".join(f"- `{d.label}`" for d in TALENTSOFT_STATE_DIPLOMAS),
    )
    documents_requis = DocumentListField(
        "Obligatoire",
        help_text="Documents obligatoires pour candidater, sans doublon : `CV`, "
        f"`LETTRE_MOTIVATION`, `PORTFOLIO`. {_OPTIONAL_HELP_TEXT}",
    )
    documents_optionnels = DocumentListField(
        "Facultatif",
        help_text="Documents facultatifs pour candidater, sans doublon : `CV`, "
        "`LETTRE_MOTIVATION`, `PORTFOLIO`. Un document ne peut pas être à la fois "
        "dans `documents_requis` et dans `documents_optionnels`. "
        f"{_OPTIONAL_HELP_TEXT}",
    )
    competences_requises = serializers.CharField(
        max_length=2000,
        required=False,
        allow_blank=True,
        allow_null=True,
        help_text=_markdown_help_text(
            f"Compétences attendues du candidat. {_OPTIONAL_HELP_TEXT}"
        ),
        validators=[_validate_markdown],
    )
    # A null list, never a null element: many=True would allow both.
    langues = serializers.ListSerializer(
        child=LanguageInputSerializer(),
        required=False,
        allow_null=True,
        help_text="Langues attendues, chacune avec son niveau. Chaque langue ne "
        f"peut être citée qu'une fois. {_OPTIONAL_HELP_TEXT}",
    )

    def validate_specialisations(self, value):
        if value is None:
            return None
        return list(dict.fromkeys(value))

    def validate_langues(self, value):
        if value is None:
            return None
        iso_codes = [langue["iso_code"] for langue in value]
        if len(iso_codes) != len(set(iso_codes)):
            raise serializers.ValidationError(DUPLICATE_LANGUAGE)
        return value

    def validate(self, attrs):
        both = set(attrs.get("documents_requis") or []) & set(
            attrs.get("documents_optionnels") or []
        )
        if both:
            raise serializers.ValidationError(
                {
                    "documents_optionnels": "Un document ne peut pas être à la fois "
                    "requis et facultatif : " + ", ".join(sorted(both)) + "."
                }
            )
        return attrs


class ConditionsInputSerializer(serializers.Serializer):
    salaire_titulaire = serializers.CharField(
        max_length=100,
        required=False,
        allow_null=True,
        allow_blank=True,
        help_text="Rémunération proposée à un fonctionnaire, en texte libre "
        "(ex. `Selon grille indiciaire`). "
        f"{_OPTIONAL_HELP_TEXT}",
    )
    salaire_contractuel = serializers.CharField(
        max_length=100,
        required=False,
        allow_null=True,
        allow_blank=True,
        help_text="Rémunération proposée à un contractuel, en texte libre "
        "(ex. `2 500 € brut mensuel`). "
        f"{_OPTIONAL_HELP_TEXT}",
    )
    debut_contrat = serializers.DateTimeField(
        allow_null=True,
        required=False,
        help_text=f"Date de début du contrat. {_DATE_HELP_TEXT} {_OPTIONAL_HELP_TEXT}",
    )
    fin_contrat = serializers.DateTimeField(
        allow_null=True,
        required=False,
        help_text=f"Date de fin du contrat. {_DATE_HELP_TEXT} {_OPTIONAL_HELP_TEXT}",
    )
    duree_contrat = serializers.CharField(
        max_length=100,
        required=False,
        allow_null=True,
        allow_blank=True,
        help_text="Durée du contrat, en texte libre (ex. `3 ans`). "
        f"{_OPTIONAL_HELP_TEXT}",
    )
    temps_travail = serializers.ChoiceField(
        choices=[(c.name, c.value) for c in WorkingTime],
        help_text="Quotité du poste : `TEMPS_PLEIN` (temps complet), "
        "`TEMPS_PARTIEL` (temps non complet, moins de 35 heures par semaine) ou "
        "`NON_DEFINI`. `TEMPS_PARTIEL` décrit la quotité du poste, pas le temps "
        "partiel qu'un agent peut demander.",
    )
    ouvert_aux_militaires = serializers.ChoiceField(
        choices=[(c.name, c.value) for c in OpenToMilitary],
        required=False,
        allow_null=True,
        help_text="`OUI` si le poste est ouvert aux militaires, `NON` sinon. "
        f"{_OPTIONAL_HELP_TEXT}",
    )
    lieu_de_travail = serializers.ChoiceField(
        choices=[(c.name, c.value) for c in WorkingPlace],
        help_text="`TELETRAVAIL` si le télétravail est possible, `SUR_SITE` "
        "sinon, `NON_DEFINI` si l'information n'est pas connue.",
    )
    management = serializers.ChoiceField(
        choices=[(c.name, c.value) for c in Management],
        required=False,
        allow_null=True,
        help_text="`AVEC` si le poste comporte de l'encadrement, `SANS` sinon. "
        f"{_OPTIONAL_HELP_TEXT}",
    )
    bases_legales = serializers.CharField(
        max_length=1500,
        required=False,
        allow_null=True,
        help_text=_markdown_help_text(
            "Fondement juridique du recrutement (articles de loi, décrets…). "
            f"{_OPTIONAL_HELP_TEXT}"
        ),
        validators=[_validate_markdown],
    )
    note_ouverture_poste_url = serializers.URLField(
        required=False,
        allow_null=True,
        help_text="Lien vers l'avis de vacance publié au Journal officiel, "
        "en `https` sur `legifrance.gouv.fr` ou `www.legifrance.gouv.fr` (ex. "
        f"`https://www.legifrance.gouv.fr/jorf/id/JORFTEXT…`). {_OPTIONAL_HELP_TEXT}",
    )

    def validate_note_ouverture_poste_url(self, value):
        if value is None:
            return None
        url = urlparse(value)
        if url.scheme != "https" or url.hostname not in LEGIFRANCE_HOSTS:
            raise serializers.ValidationError(
                "Le lien doit être en https et pointer vers l'avis de vacance "
                "publié sur legifrance.gouv.fr."
            )
        return value


class ContactsInputSerializer(serializers.Serializer):
    role = serializers.ChoiceField(
        choices=CONTACT_ROLES,
        help_text="`principal` pour la personne à contacter, `autre` pour une "
        "autre personne à contacter. Au plus un contact par rôle.",
    )
    texte = serializers.CharField(
        max_length=100,
        help_text="Contact en texte libre (nom, fonction, e-mail, téléphone…).",
    )
    emails = serializers.ListField(
        child=serializers.EmailField(),
        default=list,
        allow_null=True,
        allow_empty=True,
        help_text="E-mails présents dans `texte`, dans l'ordre d'apparition. "
        f"{_OPTIONAL_HELP_TEXT}",
    )

    def validate_texte(self, value):
        if not any(char.isalnum() for char in value):
            raise serializers.ValidationError(
                "Le texte doit contenir au moins une lettre ou un chiffre."
            )
        return value

    def validate_emails(self, value):
        if value is None:
            return []
        return list(dict.fromkeys(value))


class PublicationInputSerializer(serializers.Serializer):
    debut_publication = serializers.DateTimeField(
        help_text=f"Date de début de publication de l'offre. {_DATE_HELP_TEXT}",
    )
    fin_publication = serializers.DateTimeField(
        help_text=f"Date de fin de publication de l'offre. {_DATE_HELP_TEXT}",
    )
    fin_candidature = serializers.DateTimeField(
        allow_null=True,
        required=False,
        help_text="Date limite de candidature. "
        f"{_DATE_HELP_TEXT} {_OPTIONAL_HELP_TEXT}",
    )
    debut_vacance_poste = serializers.DateTimeField(
        allow_null=True,
        required=False,
        help_text="Date à partir de laquelle le poste est vacant. "
        f"{_DATE_HELP_TEXT} {_OPTIONAL_HELP_TEXT}",
    )


class OffersInputSerializer(serializers.Serializer):
    identification = IdentityInputSerializer(
        help_text="Identification de l'offre : le couple `reference` + source "
        "désigne l'offre à mettre à jour ; une référence inconnue crée l'offre.",
    )

    # general infos
    titre = serializers.CharField(
        max_length=150,
        help_text="Intitulé de l'offre, affiché aux candidats.",
    )
    titre_long = serializers.CharField(
        max_length=1500,
        required=False,
        allow_null=True,
        allow_blank=True,
        help_text="Intitulé long, à ne renseigner que s'il diffère de `titre` : une "
        "offre dont le `titre_long` est identique à `titre` est rejetée. "
        f"{_OPTIONAL_HELP_TEXT}",
    )
    organisation = OrganismeInputSerializer(
        help_text="Organisme qui recrute.",
    )
    url_offre = serializers.URLField(
        max_length=200,
        required=False,
        allow_null=True,
        help_text=f"Lien vers l'offre sur le site de la source. {_OPTIONAL_HELP_TEXT}",
    )
    url_candidature = serializers.URLField(
        max_length=200,
        allow_null=True,
        required=False,
        help_text="Lien pour candidater. Renseigner soit `url_candidature`, soit "
        "`email_candidature`, mais pas les deux : l'autre est omis ou `null`. Omettre "
        "les deux si `gestion_ats` vaut `true`. 200 "
        "caractères maximum, une fois normalisé (voir le "
        f"[guide]({_GUIDE_API_URL}#informations-generales)).",
    )
    email_candidature = serializers.EmailField(
        max_length=254,
        allow_null=True,
        required=False,
        help_text="Adresse e-mail à laquelle candidater. Renseigner soit "
        "`url_candidature`, soit `email_candidature`, mais pas les deux : l'autre "
        "est omis ou `null`. Omettre les deux si `gestion_ats` vaut `true`.",
    )
    gestion_ats = serializers.BooleanField(
        default=False,
        allow_null=True,
        help_text="`true` si les candidatures sont gérées dans l'ATS de CSPLab : "
        "`url_candidature` et `email_candidature` sont alors omis ou `null`. Omis ou "
        "`null`, il vaut `false`.",
    )

    # classification
    profession = ProfessionInputSerializer(
        help_text="Métier de l'offre, dans le référentiel des métiers.",
    )
    categories = serializers.MultipleChoiceField(
        choices=[(c.name, c.value) for c in Category],
        allow_empty=False,
        error_messages={"empty": "Au moins une catégorie est obligatoire."},
        help_text="Catégories hiérarchiques de l'offre, au moins une, enregistrées "
        "dans l'ordre d'envoi, sans doublon : "
        + ", ".join(f"`{c.name}` ({c.label})" for c in Category)
        + ". Une seule catégorie par offre, sauf pour les sources autorisées à en "
        "envoyer plusieurs.",
    )
    nature_offre = serializers.ChoiceField(
        choices=[(c.name, c.value) for c in OfferNature],
        help_text="Public visé par l'offre : "
        + ", ".join(f"`{c.name}` ({c.label.lower()})" for c in OfferNature)
        + ".",
    )
    type_contrat = serializers.ChoiceField(
        choices=[(c.name, c.value) for c in ContractKind],
        allow_blank=True,
        allow_null=True,
        required=False,
        help_text="Type de contrat proposé : "
        + ", ".join(f"`{c.name}` ({c.label})" for c in ContractKind)
        + ". Omis ou `null` si l'offre n'est pas soumise à contractualisation.",
    )
    vacance_poste = serializers.ChoiceField(
        choices=[(c.name, c.value) for c in JobVacancyStatus]
        + [
            (deprecated, f"Déprécié, utiliser {c.name}")
            for deprecated, c in DEPRECATED_JOB_VACANCIES.items()
        ],
        allow_null=True,
        required=False,
        help_text="Statut du poste : "
        + ", ".join(f"`{c.name}` ({c.label.lower()})" for c in JobVacancyStatus)
        + ". Omis ou `null` si l'information n'est pas connue. Ne pas utiliser `OUI` "
        "ni `NON` : ces valeurs sont dépréciées et seront rejetées à partir du "
        f"{DEPRECATED_JOB_VACANCIES_END:%d/%m/%Y}. D'ici là, elles sont converties en "
        "`VACANT` et `SUSCEPTIBLE_VACANT`.",
    )
    nombre_postes = serializers.IntegerField(
        min_value=1,
        max_value=MAX_POSITIONS_PER_OFFER,
        default=DEFAULT_POSITIONS_PER_OFFER,
        allow_null=True,
        help_text="Nombre de postes à pourvoir avec cette offre, de 1 à "
        f"{MAX_POSITIONS_PER_OFFER}. Omis ou `null`, il vaut "
        f"{DEFAULT_POSITIONS_PER_OFFER}.",
    )

    description = DescriptionInputSerializer(
        help_text="Textes de l'offre, en Markdown.",
    )
    localisation = serializers.ListSerializer(
        child=LocalisationInputSerializer(),
        required=False,
        allow_null=True,
        max_length=MAX_LOCALISATIONS_PER_OFFER,
        error_messages={
            "max_length": (f"Au plus {MAX_LOCALISATIONS_PER_OFFER} lieux par offre.")
        },
        help_text=f"Lieux de l'offre, {MAX_LOCALISATIONS_PER_OFFER} au plus, "
        "conservés dans l'ordre d'envoi : le premier est le lieu principal. Un même "
        "lieu (`pays`, `region`, `departement` et `localisation_label`) ne peut "
        f"figurer qu'une fois. {_OPTIONAL_HELP_TEXT} Voir le [bloc « Localisation "
        f"» du guide]({_GUIDE_API_URL}"
        "#bloc-localisation-localisation-liste-facultatif).",
    )
    criteres = CriteriaInputSerializer(
        required=False,
        allow_null=True,
        help_text=f"Critères attendus des candidats. {_OPTIONAL_HELP_TEXT}",
    )
    conditions = ConditionsInputSerializer(
        required=False,
        allow_null=True,
        help_text=f"Conditions d'emploi du poste. {_OPTIONAL_HELP_TEXT}",
    )
    contacts = serializers.ListSerializer(
        child=ContactsInputSerializer(),
        required=False,
        allow_null=True,
        help_text="Personnes à contacter, au plus une par rôle, renvoyées dans "
        f"l'ordre `principal` puis `autre`. {_OPTIONAL_HELP_TEXT}",
    )
    publication = PublicationInputSerializer(
        help_text="Dates de publication et de candidature de l'offre.",
    )

    def validate_categories(self, value):
        if len(self.initial_data["categories"]) != len(value):
            raise serializers.ValidationError(DUPLICATE_CATEGORY)
        if len(value) > 1 and not self.context.get("allow_multiple_categories", False):
            raise serializers.ValidationError(MULTIPLE_CATEGORIES_NOT_ALLOWED)
        return value

    def validate_nombre_postes(self, value: int | None) -> int:
        return DEFAULT_POSITIONS_PER_OFFER if value is None else value

    def validate_vacance_poste(self, value: str | None) -> str | None:
        if value not in DEPRECATED_JOB_VACANCIES:
            return value
        replacement = DEPRECATED_JOB_VACANCIES[value].name
        if timezone.now() >= DEPRECATED_JOB_VACANCIES_END:
            raise serializers.ValidationError(
                f"`{value}` n'est plus accepté depuis le "
                f"{DEPRECATED_JOB_VACANCIES_END:%d/%m/%Y} : utiliser `{replacement}`."
            )
        return replacement

    def validate_url_candidature(self, value: str | None) -> str | None:
        if not value:
            return value
        field = self.fields["url_candidature"]
        try:
            normalized = str(HttpUrl(value))
        except PydanticValidationError as e:
            raise serializers.ValidationError(INVALID_APPLICATION_URL) from e
        if len(normalized) > field.max_length:
            field.fail("max_length", max_length=field.max_length)
        return normalized

    def validate_localisation(self, value):
        if not value:
            return value
        keys = [
            (
                localisation["pays"],
                localisation.get("region") or "",
                localisation.get("departement") or "",
                localisation.get("localisation_label") or "",
            )
            for localisation in value
        ]
        if len(keys) != len(set(keys)):
            raise serializers.ValidationError(
                "Un même lieu (pays, région, département et libellé) ne peut "
                "figurer qu'une fois."
            )
        return value

    def validate_contacts(self, value):
        if value is None:
            return None
        roles = [contact["role"] for contact in value]
        if len(roles) != len(set(roles)):
            raise serializers.ValidationError("Au plus un contact par rôle.")
        return sorted(value, key=lambda contact: CONTACT_ROLES.index(contact["role"]))

    def validate(self, data):
        if data.get("titre_long") == data["titre"]:
            raise serializers.ValidationError(
                {"titre_long": "Le titre long doit différer du titre, sinon l'omettre."}
            )
        channels = ("url_candidature", "email_candidature", "gestion_ats")
        if sum(bool(data.get(channel)) for channel in channels) != 1:
            raise serializers.ValidationError(
                "Renseigner un seul mode de candidature : url_candidature, "
                "email_candidature ou gestion_ats à true."
            )
        return data

    def to_pending_offer(self, source_id: UUID) -> PendingOffer:
        data = self.validated_data
        description = data["description"]
        profession = data["profession"]
        publication = data["publication"]
        conditions = data.get("conditions") or None
        debut_contrat = conditions.get("debut_contrat") if conditions else None
        criteria = OfferCriteria.from_dict(data.get("criteres"))

        offer = OfferModel(
            id=uuid4(),
            source_id=source_id,
            reference=data["identification"]["reference"],
            verse=Verse(data["identification"]["versant"]).value,
            title=data["titre"],
            long_title=data.get("titre_long") or None,
            profile=description.get("profil") or "",
            mission=description.get("mission") or "",
            employer=description.get("employeur") or None,
            complements=description.get("complements") or None,
            exercise_conditions=description.get("conditions_exercice") or None,
            service_description=description.get("descriptif_service") or None,
            organization=data["organisation"]["nom"],
            talentsoft_organisme_entity_code_id=data["organisation"].get(
                "talentsoft_organisme_entity_code"
            )
            or None,
            organisme_id=data["organisation"].get("organisme_id"),
            categories=[Category(category).value for category in data["categories"]],
            offer_nature=OfferNature(data["nature_offre"]).value,
            offer_url=data.get("url_offre") or None,
            code_emploi_csp=profession["metier"],
            job_family_referential=profession.get("referentiel"),
            local_job_code=profession.get("code_emploi_local"),
            functional_area_code=profession.get("domaine"),
            publication_date=publication["debut_publication"],
            end_publication_date=publication["fin_publication"],
            application_deadline=publication.get("fin_candidature"),
            job_vacancy_date=publication.get("debut_vacance_poste"),
            beginning_date=debut_contrat or None,
            application_url=data.get("url_candidature"),
            application_email=data.get("email_candidature"),
            managed_ats=bool(data["gestion_ats"]),
            contract_kind=data.get("type_contrat") or None,
            job_vacancy=data.get("vacance_poste") or None,
            position_count=data["nombre_postes"],
            criteria=criteria.to_dict() if criteria else None,
            conditions=conditions,
            contacts=list(data["contacts"]) if data.get("contacts") else None,
            archived_at=None,
        )
        return PendingOffer(
            offer=offer,
            localisations=[
                _to_localisation(localisation)
                for localisation in data.get("localisation") or []
                if localisation
            ],
        )


def _to_localisation(data: dict) -> Localisation:
    return Localisation(
        area=GeographicalArea(data["zone_geographique"]),
        country=Country(data["pays"]),
        region=Region(code=data["region"]) if data["region"] else None,
        department=(
            Department(code=data["departement"]) if data["departement"] else None
        ),
        label=data.get("localisation_label") or None,
        latitude=data.get("latitude"),
        longitude=data.get("longitude"),
    )


class UpsertOffersRequestSerializer(serializers.Serializer):
    source_id = serializers.UUIDField()
    offres = serializers.ListField(
        child=serializers.DictField(),
        min_length=1,
        max_length=100,
    )


class UpsertOfferStatusSerializer(serializers.Serializer):
    index = serializers.IntegerField(
        help_text="Position de l'offre dans `offres` du payload (à partir de 0)"
    )
    reference = serializers.CharField(
        help_text="Référence de l'offre, fournie ou générée"
    )
    statut = serializers.ChoiceField(
        choices=["creee", "mise_a_jour"],
        help_text="`creee` si l'offre a été créée, "
        "`mise_a_jour` si elle a été mise à jour",
    )


class UpsertOfferErrorSerializer(serializers.Serializer):
    index = serializers.IntegerField(
        help_text="Position de l'offre dans `offres` du payload (à partir de 0)"
    )
    offre = IdentityInputSerializer(help_text="Identification de l'offre rejetée")
    error = serializers.DictField(help_text="Détail de l'erreur de validation")


class UpsertOffersResponseSerializer(serializers.Serializer):
    creees = serializers.IntegerField(help_text="Nombre d'offres créées")
    mises_a_jour = serializers.IntegerField(help_text="Nombre d'offres mises à jour")
    offres = serializers.ListField(
        child=UpsertOfferStatusSerializer(),
        help_text=(
            "Offres créées ou mises à jour, avec leur référence finale "
            "(générée si `identification.reference` vaut `auto`)"
        ),
    )
    errors = serializers.ListField(
        child=UpsertOfferErrorSerializer(),
        help_text="Offres rejetées avec le détail de l'erreur",
    )


class OrganismeLocalisationInputSerializer(serializers.Serializer):
    zone_geographique = serializers.ChoiceField(
        choices=[(c.value, c.name) for c in GeographicalArea]
    )
    pays = serializers.CharField(
        max_length=3,
        min_length=3,
        help_text="Code pays ISO 3166-1 alpha-3, en majuscules (ex. `FRA`).",
    )
    region = serializers.ChoiceField(
        choices=sorted(Region.VALID_CODES, key=lambda x: x),
        allow_null=True,
    )
    departement = serializers.ChoiceField(
        choices=sorted(Department.VALID_CODES, key=lambda x: x),
        allow_null=True,
    )
    latitude = serializers.FloatField(
        allow_null=True, required=False, min_value=-90, max_value=90
    )
    longitude = serializers.FloatField(
        allow_null=True, required=False, min_value=-180, max_value=180
    )

    def validate_pays(self, value: str) -> str:
        return validate_country_code(value)

    def validate(self, data):
        _validate_subdivision_matches_country(data, "un organisme localisé")
        return data


class OrganismeUpsertInputSerializer(serializers.Serializer):
    nom = serializers.CharField(max_length=255)
    versant = serializers.ChoiceField(choices=[v.value for v in Verse])
    siret = serializers.CharField(max_length=14)
    parent_external_id = serializers.CharField(
        max_length=50,
        allow_null=True,
        help_text=(
            "external_id de l'organisme parent, dans le même référentiel, "
            "ou null. Le parent existe déjà ou figure dans le même lot."
        ),
    )
    external_id = serializers.CharField(max_length=50)
    referentiel = serializers.CharField(max_length=50)
    millesime = serializers.CharField(max_length=25)
    gestion_ats = serializers.BooleanField(required=False, allow_null=True)
    date_creation = serializers.DateTimeField(required=False, allow_null=True)
    date_derniere_activite = serializers.DateTimeField(required=False, allow_null=True)
    localisation = OrganismeLocalisationInputSerializer(required=False, allow_null=True)


class UpsertOrganismesRequestSerializer(serializers.Serializer):
    organismes = serializers.ListField(
        child=serializers.DictField(),
        min_length=1,
        max_length=100,
    )


class UpsertOrganismesResponseSerializer(serializers.Serializer):
    created = serializers.IntegerField()
    updated = serializers.IntegerField()
    errors = serializers.ListField(child=serializers.DictField())


class ListOrganismesFiltersSerializer(serializers.Serializer):
    versant = _CommaSeparatedEnumField(
        Verse,
        "versant",
        help_text="Valeurs séparées par une virgule (ex. `FPE,FPT`).",
        source="versants",
    )
    siret = serializers.CharField(
        required=False,
        min_length=14,
        max_length=14,
        help_text="SIRET exact de l'organisme (14 caractères).",
    )
    nom = serializers.CharField(
        required=False,
        max_length=255,
        help_text=(
            "Recherche partielle sur le nom, insensible à la casse et aux accents."
        ),
        source="name",
    )
    departement = serializers.ChoiceField(
        choices=sorted(Department.VALID_CODES),
        required=False,
        help_text="Code du département de l'organisme (ex. `75`, `2A`, `971`).",
        source="department",
    )
    referentiel = serializers.ChoiceField(
        choices=PUBLIC_ORGANISME_REFERENTIELS,
        required=False,
        help_text="Référentiel source de l'organisme.",
    )


class OrganismeLocalisationPublicSerializer(serializers.Serializer):
    zone_geographique = serializers.CharField(source="area")
    pays = serializers.CharField(source="country")
    region = serializers.CharField(allow_null=True)
    departement = serializers.CharField(source="department", allow_null=True)


class OrganismePublicSerializer(serializers.ModelSerializer):
    nom = serializers.CharField(
        help_text="Nom de référence, à reprendre dans `organisation.nom` de l'API "
        "d'ingestion d'offres."
    )
    siret = serializers.CharField(
        help_text="SIRET à renseigner dans `organisation.siret` de l'API "
        "d'ingestion d'offres."
    )
    parent_id = serializers.UUIDField(
        allow_null=True, help_text="Identifiant de l'organisme parent."
    )
    referentiel = serializers.ChoiceField(
        choices=PUBLIC_ORGANISME_REFERENTIELS,
        help_text="Référentiel source. Avec "
        "`external_id`, identifie l'organisme pour la création, la mise à jour et "
        "la suppression.",
    )
    external_id = serializers.CharField(
        allow_null=True, help_text="Identifiant dans le référentiel source."
    )
    millesime = serializers.CharField(
        allow_null=True,
        help_text="Version du référentiel source dont provient l'organisme.",
    )
    localisation = OrganismeLocalisationPublicSerializer(allow_null=True)

    class Meta:
        model = OrganismeModel
        fields = [
            "id",
            "nom",
            "versant",
            "siret",
            "parent_id",
            "referentiel",
            "external_id",
            "millesime",
            "localisation",
        ]
        read_only_fields = fields


class OrganismeDeleteInputSerializer(serializers.Serializer):
    referentiel = serializers.CharField(max_length=50)
    external_id = serializers.CharField(max_length=50)


class SupprimerOrganismesRequestSerializer(serializers.Serializer):
    organismes = serializers.ListField(
        child=OrganismeDeleteInputSerializer(),
        min_length=1,
        max_length=100,
    )


class SupprimerOrganismesResponseSerializer(serializers.Serializer):
    deleted = serializers.IntegerField()
    not_found = serializers.ListField(child=serializers.DictField())


class TalentsoftOrganismeUpsertInputSerializer(serializers.Serializer):
    organisme_id = serializers.UUIDField(required=False, allow_null=True, default=None)
    entity_code = serializers.CharField(max_length=50)
    code = serializers.IntegerField()
    parent_code = serializers.IntegerField(required=False, allow_null=True)
    has_children = serializers.BooleanField(required=False, default=False)
    name = serializers.CharField(max_length=255)
    description = serializers.CharField(
        required=False, allow_null=True, allow_blank=True
    )
    url = serializers.URLField(
        required=False, allow_null=True, allow_blank=True, max_length=500
    )
    phone_number = serializers.CharField(
        required=False, allow_null=True, allow_blank=True, max_length=50
    )
    post_code = serializers.CharField(
        required=False, allow_null=True, allow_blank=True, max_length=20
    )
    latitude = serializers.FloatField(required=False, allow_null=True)
    longitude = serializers.FloatField(required=False, allow_null=True)
    parent_name = serializers.CharField(
        required=False, allow_null=True, allow_blank=True, max_length=255
    )
    logo_url = serializers.URLField(
        required=False, allow_null=True, allow_blank=True, max_length=500
    )
    max_delay_for_consent = serializers.IntegerField(required=False, allow_null=True)
    retention_period = serializers.IntegerField(required=False, allow_null=True)
    general_conditions = serializers.CharField(
        required=False, allow_null=True, allow_blank=True
    )
    personal_data_consent = serializers.CharField(
        required=False, allow_null=True, allow_blank=True
    )


@extend_schema_field(TalentsoftOrganismeUpsertInputSerializer(many=True))
class _TalentsoftOrganismeListField(serializers.ListField):
    pass


class UpsertTalentsoftOrganismesRequestSerializer(serializers.Serializer):
    talentsoft_organismes = _TalentsoftOrganismeListField(
        child=serializers.DictField(),
        min_length=1,
        max_length=100,
        help_text=(
            "Liste d'organismes Talentsoft à créer ou mettre à jour (min: 1, max: 100)."
        ),
    )


class UpsertTalentsoftOrganismesResponseSerializer(serializers.Serializer):
    created = serializers.IntegerField(help_text="Nombre d'organismes Talentsoft créés")
    updated = serializers.IntegerField(
        help_text="Nombre d'organismes Talentsoft mis à jour"
    )
    errors = serializers.ListField(
        child=serializers.DictField(),
        help_text="Organismes Talentsoft rejetés avec le détail de l'erreur",
    )
