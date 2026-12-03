import logging
import re
from datetime import datetime
from typing import List, Optional, cast
from uuid import UUID

import sentry_sdk
from pydantic import HttpUrl, TypeAdapter, ValidationError
from referentiel.value_objects.area import GeographicalArea
from referentiel.value_objects.category import Category
from referentiel.value_objects.contract_kind import ContractKind
from referentiel.value_objects.country import Country
from referentiel.value_objects.departement_region import (
    chef_lieu_department_for_region,
    overseas_region_for_department,
    overseas_territory_for_country,
    zone_pour_departement,
)
from referentiel.value_objects.department import Department
from referentiel.value_objects.experience_level import ExperienceLevel
from referentiel.value_objects.language import Language
from referentiel.value_objects.language_level import LanguageLevel
from referentiel.value_objects.limit_date import LimitDate
from referentiel.value_objects.localisation import FRANCE, Localisation
from referentiel.value_objects.offer_conditions import (
    JobVacancy,
    Management,
    WorkingPlace,
    WorkingTime,
)
from referentiel.value_objects.offer_nature import OfferNature
from referentiel.value_objects.region import Region
from referentiel.value_objects.required_document import (
    TALENTSOFT_REQUIRED_DOCUMENTS,
    RequiredDocument,
)
from referentiel.value_objects.state_diploma import (
    talentsoft_state_diploma_by_client_code,
)
from referentiel.value_objects.verse import Verse

from domain.entities.offer import Offer
from domain.entities.raw_offer import RawOffer
from domain.repositories.sources_repository import ISourcesRepository
from domain.value_objects.contact import Contact, ContactRole
from domain.value_objects.email import extract_emails
from infrastructure.exceptions.exceptions import (
    TalentsoftOfferNotPublished,
    TalentsoftOfferWithMisfiledStateDiploma,
    TalentsoftOfferWithSeveralLocations,
)
from infrastructure.external_gateways.dtos.talentsoft_dtos import (
    TalentsoftCodedObject,
    TalentsoftCustomCodeTable,
    TalentsoftCustomFields,
    TalentsoftDetailOffer,
    TalentsoftDynamicField,
    TalentsoftLanguage,
    TalentsoftOrganisation,
)
from infrastructure.gateways.html_to_markdown import html_to_markdown
from infrastructure.gateways.transcoding import (
    SourceTranscoder,
    load_transcoders_by_slug,
)

logger = logging.getLogger(__name__)

_LEGIFRANCE_URL = re.compile(r"https?://((?:www\.)?legifrance\.gouv\.fr/\S+)")

WORKING_TIME_QUOTA_TYPE = "Quotité de temps de travail"

NOT_PUBLISHED_CONTRACT_TYPE = "NE_PAS_PUBLIER"

# Looked up in verses.csv, so that a source can give a default verse.
MISSING_SALARY_RANGE = "UNK"

# Abroad, the area cannot be deduced from a department: it is read from
# geographicalLocation[0].
_AREA_BY_TALENTSOFT_CODE: dict[str, GeographicalArea] = {
    "_TS_CO_GeographicalArea_Afrique": GeographicalArea.AFRIQUE,
    "_TS_CO_GeographicalArea_AmriquesCaraibe": GeographicalArea.AMERIQUE,
    "_TS_CO_GeographicalArea_Asie": GeographicalArea.ASIE,
    "_TS_CO_GeographicalArea_Europe": GeographicalArea.EUROPE,
    "_TS_CO_GeographicalArea_MoyenOrientAfriqueduNord": (
        GeographicalArea.MOYEN_ORIENT_AFRIQUE_DU_NORD
    ),
    "_TS_CO_GeographicalArea_Ocanie": GeographicalArea.OCEANIE,
}

_country_adapter = TypeAdapter(Country)

# Department clientCodes that are neither an INSEE code nor transcoded: two of
# them are internal identifiers of the talentsoft-main instance.
_TALENTSOFT_DEPARTMENT_CODES: dict[str, str] = {
    "_TS_CO_Department_NouvelleCaldonie988": "988",
    "_TS_d623ebaa-8a96-434b-8d4f-302df507f7bf": "977",  # Saint-Barthélemy (977)
    "_TS_171e5c6b-a77a-43d1-8e0c-d498b38ccf16": "978",  # Saint-Martin (978)
}

_TALENTSOFT_TO_SPECIALISATIONS: dict[str, str] = {
    "_TS_CO_Specialisation_1": "Formations générales",
    "_TS_CO_Specialisation_2": "Spécialités pluriscientifiques",
    "_TS_CO_Specialisation_3": "Physique-chimie",
    "_TS_CO_Specialisation_4": "Chimie-biologie, biochimie",
    "_TS_CO_Specialisation_5": "Sciences naturelles (biologie-géologie)",
    "_TS_CO_Specialisation_7": "Physique",
    "_TS_CO_Specialisation_9": "Sciences de la Terre",
    "_TS_CO_Specialisation_10": "Sciences de la vie",
    "_TS_CO_Specialisation_11": (
        "Sciences humaines et droit- Spécialités pluridisciplinaires"
    ),
    "_TS_CO_Specialisation_12": "Géographie",
    "_TS_CO_Specialisation_13": "Economie",
    "_TS_CO_Specialisation_14": (
        "Sciences humaines & droit- Sciences (y compris démographie, anthropologie"
    ),
    "_TS_CO_Specialisation_15": "Psychologie",
    "_TS_CO_Specialisation_16": "Linguistique",
    "_TS_CO_Specialisation_17": "Histoire",
    "_TS_CO_Specialisation_18": "Philosophie, éthique et théologie",
    "_TS_CO_Specialisation_19": "Droit, sciences politiques",
    "_TS_CO_Specialisation_20": (
        "Spécialités littéraires et artistiques plurivalentes"
    ),
    "_TS_CO_Specialisation_21": "Français, littérature et civilisation française",
    "_TS_CO_Specialisation_22": "Arts plastiques",
    "_TS_CO_Specialisation_23": "Musique, arts du spectacle",
    "_TS_CO_Specialisation_24": (
        "Autres disciplines artistiques et spécialités artistiques plurivalentes"
    ),
    "_TS_CO_Specialisation_25": "Langues et civilisations anciennes",
    "_TS_CO_Specialisation_26": (
        "Langues vivantes, civilisations étrangères et régionales"
    ),
    "_TS_CO_Specialisation_27": (
        "Technologies industrielles fondamentales (génie industriel et procédés "
        "de transformation, spécialités à dominante fonctionnelle)"
    ),
    "_TS_CO_Specialisation_28": (
        "Technologies de commandes des transformations industrielles "
        "(automatismes et robotique industriels, informatique industrielle)"
    ),
    "_TS_CO_Specialisation_29": (
        "Spécialités plurivalentes de l'agronomie et de l'agriculture"
    ),
    "_TS_CO_Specialisation_30": (
        "Productions végétales, cultures spécialisées et protection des cultures "
        "(horticulture, viticulture, arboriculture fruitière...)"
    ),
    "_TS_CO_Specialisation_31": (
        "Productions animales, élevage spécialisé, aquaculture, soins aux "
        "animaux (y compris vétérinaire)"
    ),
    "_TS_CO_Specialisation_32": "Forêts, espaces naturels, faune sauvage, pêche",
    "_TS_CO_Specialisation_33": (
        "Aménagement paysager (parcs, jardins, espaces verts, terrains de sport)"
    ),
    "_TS_CO_Specialisation_34": (
        "Production-Transformation : Spécialités pluritechnologiques des "
        "transformations"
    ),
    "_TS_CO_Specialisation_35": (
        "Production-Transformation : Agro-alimentaire, alimentation, cuisine"
    ),
    "_TS_CO_Specialisation_36": (
        "Production-Transformation : Transformations chimiques et apparentées "
        "(y compris industrie pharmaceutique)"
    ),
    "_TS_CO_Specialisation_37": (
        "Production-Transformation : Métallurgie (y compris sidérurgie, "
        "fonderie, non-ferreux)"
    ),
    "_TS_CO_Specialisation_38": (
        "Production-Transformation : Matériaux de construction, verre, céramique"
    ),
    "_TS_CO_Specialisation_39": (
        "Production-Transformation : Plasturgie, matériaux composites"
    ),
    "_TS_CO_Specialisation_40": "Production-Transformation : Papier, carton",
    "_TS_CO_Specialisation_41": (
        "Production-Transformation : Energie, génie climatique (y compris "
        "énergie nucléaire, thermique, hydraulique ; utilités ; froid, "
        "climatisation, chauffage)"
    ),
    "_TS_CO_Specialisation_42": (
        "Spécialités pluritechnologiques. Génie civil, construction, bois"
    ),
    "_TS_CO_Specialisation_43": "Mines et carrières, génie civil, topographie",
    "_TS_CO_Specialisation_44": "Bâtiment : construction et couverture",
    "_TS_CO_Specialisation_45": "Bâtiment : finitions",
    "_TS_CO_Specialisation_46": "Travail du bois et de l'ameublement",
    "_TS_CO_Specialisation_47": "Matériaux souples-Spécialités pluritechnologique",
    "_TS_CO_Specialisation_48": "Textile",
    "_TS_CO_Specialisation_49": "Habillement (y compris mode, couture)",
    "_TS_CO_Specialisation_50": "Cuirs et peaux",
    "_TS_CO_Specialisation_51": (
        "Spécialités pluritechnologiques Mécanique-électricité (y compris "
        "maintenance mécano-électrique)"
    ),
    "_TS_CO_Specialisation_52": "Mécanique générale et de précision, usinage",
    "_TS_CO_Specialisation_53": "Moteurs et mécanique auto",
    "_TS_CO_Specialisation_54": "Mécanique aéronautique et spatiale",
    "_TS_CO_Specialisation_55": (
        "Structures métalliques (y compris soudure, carrosserie, coque de "
        "bateau, cellule d'avion)"
    ),
    "_TS_CO_Specialisation_56": (
        "Electricité, électronique (non compris automatismes, productique)"
    ),
    "_TS_CO_Specialisation_57": "Spécialités plurivalentes des services",
    "_TS_CO_Specialisation_58": (
        "Spécialités plurivalentes des échanges et de la gestion (y compris "
        "administration générale des entreprises et des collectivités)"
    ),
    "_TS_CO_Specialisation_59": "Transport, manutention, magasinage",
    "_TS_CO_Specialisation_60": "Commerce, vente",
    "_TS_CO_Specialisation_61": "Finance, banques, assurances",
    "_TS_CO_Specialisation_62": "Comptabilité, gestion",
    "_TS_CO_Specialisation_63": (
        "Ressources humaines, gestion du personnel, gestion de l'emploi"
    ),
    "_TS_CO_Specialisation_64": "Spécialités plurivalentes de la communication",
    "_TS_CO_Specialisation_65": (
        "Journalisme et communication (y compris communication graphique et publicité)"
    ),
    "_TS_CO_Specialisation_66": "Techniques de l'imprimerie et de l'édition",
    "_TS_CO_Specialisation_67": (
        "Techniques de l'image et du son, métiers connexes du spectacle"
    ),
    "_TS_CO_Specialisation_68": "Secrétariat, bureautique",
    "_TS_CO_Specialisation_69": (
        "Documentation, bibliothèques, administration des données"
    ),
    "_TS_CO_Specialisation_70": (
        "Informatique, traitement de l'information, réseau de transmission des données"
    ),
    "_TS_CO_Specialisation_71": "Spécialités plurivalentes sanitaires et sociales",
    "_TS_CO_Specialisation_72": "Santé",
    "_TS_CO_Specialisation_73": "Travail social",
    "_TS_CO_Specialisation_74": "Enseignement formation",
    "_TS_CO_Specialisation_75": "Accueil, hôtellerie, tourisme",
    "_TS_CO_Specialisation_76": "Animation culturelle, sportive et de loisirs",
    "_TS_CO_Specialisation_77": (
        "Coiffure, esthétique et autres spécialités des services aux personnes"
    ),
    "_TS_CO_Specialisation_78": ("Services à la collectivité -sécialités plurivalente"),
    "_TS_CO_Specialisation_79": ("Aménagement du territoire, développement, urbanisme"),
    "_TS_CO_Specialisation_80": "Protection et développement du patrimoine",
    "_TS_CO_Specialisation_81": (
        "Nettoyage, assainissement, protection de l'environnement"
    ),
    "_TS_CO_Specialisation_82": (
        "Sécurité des biens et des personnes, police, surveillance (y compris "
        "hygiène et sécurité)"
    ),
    "_TS_CO_Specialisation_83": (
        "Services à la collectivité : Application des droits et statuts des personnes"
    ),
    "_TS_CO_Specialisation_84": "Services à la collectivité : Spécialités militaires",
    "_TS_CO_Specialisation_85": (
        "Développement personnel : Spécialités concernant plusieurs capacités"
    ),
    "_TS_CO_Specialisation_86": (
        "Développement personnel : Pratiques sportives (y compris arts martiaux)"
    ),
    "_TS_CO_Specialisation_87": (
        "Développement personnel : Développement des capacités mentales et "
        "apprentissage de base"
    ),
    "_TS_CO_Specialisation_88": (
        "Développement personnel : Développement des capacités "
        "comportementales et relationnelles"
    ),
    "_TS_CO_Specialisation_89": (
        "Développement personnel : Développement des capacités individuelles "
        "d'organisation"
    ),
    "_TS_CO_Specialisation_90": (
        "Développement personnel : Développement des capacités d'orientation, "
        "d'insertion ou de réinsertion sociales et professionnelles"
    ),
    "_TS_CO_Specialisation_91": (
        "Développement personnel : Jeux et activités spécifiques de loisirs"
    ),
    "_TS_CO_Specialisation_92": (
        "Développement personnel : Economie et activités domestiques"
    ),
    "_TS_CO_Specialisation_93": (
        "Développement personnel : Vie familiale, vie sociale et autres "
        "formations au développement personnel"
    ),
}

_TALENTSOFT_TO_REQUIRED_DOCUMENTS: dict[str, list[RequiredDocument]] = {
    value.client_code: list(value.documents) for value in TALENTSOFT_REQUIRED_DOCUMENTS
}


def state_diploma(
    code_table: Optional[TalentsoftCustomCodeTable],
) -> Optional[TalentsoftCustomCodeTable]:
    # Only the referential known to be misfiled is rejected: a renamed or missing
    # type keeps the value instead of rejecting every state diploma.
    if code_table is None or code_table.type == WORKING_TIME_QUOTA_TYPE:
        return None
    return code_table


def state_diploma_label(
    code_table: Optional[TalentsoftCustomCodeTable],
) -> Optional[str]:
    """Label of a state diploma already filtered by `state_diploma`."""
    if code_table is None:
        return None
    known = talentsoft_state_diploma_by_client_code(code_table.clientCode)
    return known.label if known else code_table.label.strip() or None


class OffersCleaner:
    def __init__(
        self,
        sources_repository: ISourcesRepository,
        transcoders_by_slug: Optional[dict[str, SourceTranscoder]] = None,
    ) -> None:
        self._sources_repository = sources_repository
        self._transcoders_by_slug = (
            transcoders_by_slug
            if transcoders_by_slug is not None
            else load_transcoders_by_slug()
        )

    def clean(self, raw_offer: RawOffer) -> Offer:
        if not raw_offer.data:
            raise ValueError(f"RawOffer {raw_offer.reference} has no data to clean")
        if not raw_offer.source_id:
            raise ValueError(f"RawOffer {raw_offer.reference} has no source_id")

        transcoder = self._resolve_transcoder(raw_offer.source_id)
        talentsoft_offer = TalentsoftDetailOffer.model_validate(raw_offer.data)
        if talentsoft_offer.organisation is None:
            raise ValueError(
                f"RawOffer {raw_offer.reference} has no organisation, cannot resolve "
                "talentsoft_organisme_entity_code"
            )
        self._reject_not_published_contract_type(talentsoft_offer, transcoder)
        return self._map_talentsoft_to_offer(talentsoft_offer, raw_offer, transcoder)

    def _reject_not_published_contract_type(
        self,
        talentsoft_offer: TalentsoftDetailOffer,
        transcoder: Optional[SourceTranscoder],
    ) -> None:
        if transcoder is None or talentsoft_offer.contractType is None:
            return
        client_code = talentsoft_offer.contractType.clientCode
        translated = transcoder.translate("types_de_contrat", client_code.upper())
        if translated == NOT_PUBLISHED_CONTRACT_TYPE:
            raise TalentsoftOfferNotPublished(talentsoft_offer.reference, client_code)

    def _resolve_transcoder(self, source_id: str) -> Optional[SourceTranscoder]:
        source = self._sources_repository.get_by_source_id(UUID(source_id))
        if source is None:
            return None
        return self._transcoders_by_slug.get(source.slug)

    def _map_talentsoft_to_offer(
        self,
        talentsoft_offer: TalentsoftDetailOffer,
        raw_offer: RawOffer,
        transcoder: Optional[SourceTranscoder],
    ) -> Offer:
        ts_verse = (
            talentsoft_offer.salaryRange.clientCode
            if talentsoft_offer.salaryRange
            else MISSING_SALARY_RANGE
        )
        verse = self._map_verse(ts_verse, talentsoft_offer.reference, transcoder)

        offer_nature = self._map_offer_nature(
            talentsoft_offer.contractType.clientCode
            if talentsoft_offer.contractType
            else None,
            transcoder,
        )

        contract_kind = self._map_contract_kind(
            talentsoft_offer.customFields.offer.customCodeTable2.clientCode
            if talentsoft_offer.customFields
            and talentsoft_offer.customFields.offer
            and talentsoft_offer.customFields.offer.customCodeTable2
            else None
        )

        custom_fields = talentsoft_offer.customFields or TalentsoftCustomFields()
        offer_fields = custom_fields.offer or TalentsoftDynamicField()
        description_fields = custom_fields.description or TalentsoftDynamicField()
        location_fields = custom_fields.location or TalentsoftDynamicField()
        offer_block_1 = custom_fields.offerCustomBlock1 or TalentsoftDynamicField()
        origin_fields = custom_fields.origin or TalentsoftDynamicField()
        applicant_criteria_fields = (
            custom_fields.applicantCriteria or TalentsoftDynamicField()
        )

        self._report_multiple_locations(talentsoft_offer, raw_offer.source_id)
        self._reject_misfiled_state_diploma(
            offer_block_1, talentsoft_offer, raw_offer.source_id
        )
        localisation = self._map_localisation_from_arrays(
            talentsoft_offer.geographicalLocation,
            talentsoft_offer.country,
            talentsoft_offer.region,
            talentsoft_offer.department,
            talentsoft_offer,
            transcoder,
            label=location_fields.shortText1 or None,
        )

        offer_url = self._parse_url(talentsoft_offer.offerUrl)
        application_url, application_email = self._map_application_channel(
            talentsoft_offer, origin_fields
        )
        application_deadline = self._parse_optional_date(offer_fields.date1)
        publication_date = self._parse_publication_date(
            talentsoft_offer.startPublicationDate
        )
        end_publication_date = self._parse_optional_date(
            talentsoft_offer.endPublicationDate
        )
        beginning_date = self._parse_beginning_date(talentsoft_offer.beginningDate)

        category = self._parse_category(
            talentsoft_offer.customFields.description.customCodeTable1.clientCode
            if talentsoft_offer.customFields
            and talentsoft_offer.customFields.description
            and talentsoft_offer.customFields.description.customCodeTable1
            else None,
            transcoder,
        )

        family_code_value = None
        if talentsoft_offer.offerFamilyCategory:
            family_code_value = self._map_family_code(
                talentsoft_offer.offerFamilyCategory.clientCode, transcoder
            )

        education_level = (
            self._map_education_level(
                talentsoft_offer.educationLevel.clientCode, transcoder
            )
            if talentsoft_offer.educationLevel
            else None
        )

        experience = (
            self._map_experience(
                talentsoft_offer.experienceLevel.clientCode, transcoder
            )
            if talentsoft_offer.experienceLevel
            else None
        )

        specialisations = self._map_specialisations(
            talentsoft_offer.specialisations, transcoder
        )

        languages = self._map_languages(talentsoft_offer.languages, transcoder)

        diploma = (
            talentsoft_offer.diploma.label.strip() or None
            if talentsoft_offer.diploma
            else state_diploma_label(offer_block_1.customCodeTable3)
        )

        working_place = self._map_working_place(
            talentsoft_offer.customFields.offerCustomBlock1.customCodeTable2.clientCode
            if talentsoft_offer.customFields
            and talentsoft_offer.customFields.offerCustomBlock1
            and talentsoft_offer.customFields.offerCustomBlock1.customCodeTable2
            else None,
            transcoder,
        )

        management = self._map_management(
            talentsoft_offer.customFields.offerCustomBlock1.customCodeTable1.clientCode
            if talentsoft_offer.customFields
            and talentsoft_offer.customFields.offerCustomBlock1
            and talentsoft_offer.customFields.offerCustomBlock1.customCodeTable1
            else None,
            transcoder,
        )

        working_time = self._map_working_time(
            talentsoft_offer.customFields.description.customCodeTable3.clientCode
            if talentsoft_offer.customFields
            and talentsoft_offer.customFields.description
            and talentsoft_offer.customFields.description.customCodeTable3
            else None,
            transcoder,
        )

        job_vacancy = self._map_job_vacancy(
            talentsoft_offer.professionalCategory.clientCode
            if talentsoft_offer.professionalCategory
            else None
        )

        organisme_entity_code = self._map_organisme_entity_code(
            cast(TalentsoftOrganisation, talentsoft_offer.organisation).entityCode,
            transcoder,
        )

        return Offer(
            reference=raw_offer.reference,
            source_id=UUID(cast(str, raw_offer.source_id)),
            external_id=f"{ts_verse}-{talentsoft_offer.reference}"
            if ts_verse
            else talentsoft_offer.reference,
            verse=verse,
            title=talentsoft_offer.title,
            profile=self._map_rich_text(
                talentsoft_offer.description2Formatted, talentsoft_offer.description2
            ),
            mission=self._map_rich_text(
                talentsoft_offer.description1Formatted, talentsoft_offer.description1
            ),
            category=category,
            offer_nature=offer_nature,
            contract_kind=contract_kind,
            organization=talentsoft_offer.organisationName,
            offer_url=offer_url,
            application_url=application_url,
            application_email=application_email,
            localisation=localisation,
            publication_date=publication_date,
            end_publication_date=end_publication_date,
            beginning_date=beginning_date,
            application_deadline=application_deadline,
            contract_duration=talentsoft_offer.contractDuration or None,
            employer_description=self._map_rich_text(
                description_fields.longText1Formatted, description_fields.longText1
            ),
            exercise_conditions=self._map_rich_text(
                description_fields.longText2Formatted, description_fields.longText2
            ),
            service_description=self._map_rich_text(
                description_fields.longText3Formatted, description_fields.longText3
            ),
            complements=self._map_rich_text(
                offer_block_1.longText1Formatted, offer_block_1.longText1
            ),
            required_skills=self._map_plain_text(
                self._map_rich_text(
                    applicant_criteria_fields.longText1Formatted,
                    applicant_criteria_fields.longText1,
                )
            ),
            required_documents=self._map_required_documents(
                applicant_criteria_fields.customCodeTable1.clientCode
                if applicant_criteria_fields.customCodeTable1
                else None,
                raw_offer.reference,
            ),
            legal_basis=self._map_plain_text(
                self._map_rich_text(
                    offer_block_1.longText2Formatted, offer_block_1.longText2
                )
            ),
            vacancy_notice_url=self._map_vacancy_notice_url(offer_block_1.longText3),
            education_level=education_level,
            experience=experience,
            diploma=diploma,
            languages=languages,
            specialisations=specialisations,
            family_code=family_code_value,
            working_place=working_place,
            working_time=working_time,
            management=management,
            job_vacancy=job_vacancy,
            talentsoft_organisme_entity_code=organisme_entity_code,
            contacts=self._map_contacts(origin_fields),
        )

    def _map_rich_text(self, formatted: Optional[str], raw: Optional[str]) -> str:
        return html_to_markdown(formatted or "") or raw or ""

    def _map_plain_text(self, raw: Optional[str]) -> Optional[str]:
        return (raw or "").strip() or None

    def _map_required_documents(
        self, client_code: Optional[str], reference: str
    ) -> list[RequiredDocument]:
        if not client_code:
            return []

        documents = _TALENTSOFT_TO_REQUIRED_DOCUMENTS.get(client_code)
        if documents is None:
            logger.warning(
                "Unknown required documents code %r for offer %s",
                client_code,
                reference,
            )
            return []
        return list(documents)

    def _map_vacancy_notice_url(self, raw: Optional[str]) -> Optional[HttpUrl]:
        match = _LEGIFRANCE_URL.search(raw or "")
        if match is None:
            return None
        return self._parse_url("https://" + match.group(1).rstrip(".,;"))

    def _map_verse(
        self,
        verse_str: Optional[str],
        reference: str,
        transcoder: Optional[SourceTranscoder] = None,
    ) -> Optional[Verse]:
        if not verse_str:
            return None

        if transcoder:
            verse_str = transcoder.translate("verses", verse_str) or verse_str

        verse_upper = verse_str.upper()
        if "FPT" in verse_upper:
            return Verse.FPT
        elif "FPH" in verse_upper or "APHP" in reference.upper():
            return Verse.FPH
        elif "FPE" in verse_upper or any(
            prefix in reference.upper() for prefix in ("MENJ", "OFII")
        ):
            return Verse.FPE
        return None

    def _map_offer_nature(
        self,
        offer_nature_str: Optional[str],
        transcoder: Optional[SourceTranscoder],
    ) -> Optional[OfferNature]:
        if not offer_nature_str:
            return None

        contract_upper = offer_nature_str.upper()

        if transcoder:
            csplab_code = transcoder.translate("types_de_contrat", contract_upper)
            if csplab_code is not None:
                if csplab_code not in OfferNature.values:
                    raise ValueError(
                        f"types_de_contrat maps {contract_upper!r} to unknown "
                        f"OfferNature {csplab_code!r}"
                    )
                return OfferNature(csplab_code)

        if "TITULAIRE" in contract_upper:
            return OfferNature.TITULAIRE_CONTRACTUEL
        elif "CONTRACTUEL" in contract_upper:
            return OfferNature.CONTRACTUEL
        elif "TERRITORIAL" in contract_upper:
            return OfferNature.TERRITORIAL

        return None

    def _map_contract_kind(
        self, contract_kind_str: Optional[str]
    ) -> Optional[ContractKind]:
        if not contract_kind_str:
            return None

        contract_kind_upper = contract_kind_str.upper()
        if contract_kind_upper.startswith("CDD"):
            return ContractKind.CDD

        if contract_kind_upper == "CDI":
            return ContractKind.CDI

        return None

    _WORKING_PLACE_MAPPING: dict[str, WorkingPlace] = {
        "reponse_oui": WorkingPlace.TELETRAVAIL,
        "reponse_non": WorkingPlace.SUR_SITE,
    }

    def _map_working_place(
        self,
        client_code: Optional[str],
        transcoder: Optional[SourceTranscoder] = None,
    ) -> WorkingPlace:
        if not client_code:
            return WorkingPlace.NON_DEFINI

        if transcoder:
            client_code = transcoder.translate("oui_non", client_code) or client_code

        return self._WORKING_PLACE_MAPPING.get(
            client_code.lower(), WorkingPlace.NON_DEFINI
        )

    _WORKING_TIME_MAPPING: dict[str, WorkingTime] = {
        "reponse_oui": WorkingTime.TEMPS_PLEIN,
        "reponse_non": WorkingTime.TEMPS_PARTIEL,
    }

    def _map_working_time(
        self,
        client_code: Optional[str],
        transcoder: Optional[SourceTranscoder] = None,
    ) -> WorkingTime:
        if not client_code:
            return WorkingTime.NON_DEFINI

        if transcoder:
            client_code = transcoder.translate("oui_non", client_code) or client_code

        return self._WORKING_TIME_MAPPING.get(
            client_code.lower(), WorkingTime.NON_DEFINI
        )

    _MANAGEMENT_MAPPING: dict[str, Management] = {
        "reponse_non": Management.SANS,
        "reponse_oui": Management.AVEC,
    }

    def _map_management(
        self,
        client_code: Optional[str],
        transcoder: Optional[SourceTranscoder] = None,
    ) -> Optional[Management]:
        if not client_code:
            return None

        if transcoder:
            client_code = transcoder.translate("oui_non", client_code) or client_code

        return self._MANAGEMENT_MAPPING.get(client_code.lower())

    _JOB_VACANCY_MAPPING: dict[str, JobVacancy] = {
        "STATUT01": JobVacancy.OUI,
        "STATUT02": JobVacancy.NON,
    }

    def _map_application_channel(
        self,
        talentsoft_offer: TalentsoftDetailOffer,
        origin_fields: TalentsoftDynamicField,
    ) -> tuple[Optional[HttpUrl], Optional[str]]:
        if talentsoft_offer.urlRedirectionApplicant:
            return self._parse_url(talentsoft_offer.urlRedirectionApplicant), None

        emails = extract_emails(origin_fields.shortText1)
        if emails:
            return None, emails[0]

        # Talentsoft always fills applicationUrl with its generic application
        # page: it comes last, otherwise the application e-mail would never win.
        if talentsoft_offer.applicationUrl:
            return self._parse_url(talentsoft_offer.applicationUrl), None
        return None, None

    def _map_contacts(self, origin_fields: TalentsoftDynamicField) -> list[Contact]:
        candidates = [
            Contact.from_text(ContactRole.PRINCIPAL, origin_fields.shortText2),
            Contact.from_text(ContactRole.AUTRE, origin_fields.shortText3),
        ]
        return [contact for contact in candidates if contact is not None]

    def _map_job_vacancy(self, client_code: Optional[str]) -> Optional[JobVacancy]:
        if not client_code:
            return None

        return self._JOB_VACANCY_MAPPING.get(client_code.upper())

    def _extract_coordinates(
        self, talentsoft_offer: TalentsoftDetailOffer
    ) -> tuple[Optional[float], Optional[float]]:
        offer_coordinates = self._extract_offer_coordinates(talentsoft_offer)
        if offer_coordinates is not None:
            return offer_coordinates
        if talentsoft_offer.organisation and talentsoft_offer.organisation.geolocation:
            return (
                talentsoft_offer.organisation.geolocation.latitude,
                talentsoft_offer.organisation.geolocation.longitude,
            )
        return None, None

    def _extract_offer_coordinates(
        self, talentsoft_offer: TalentsoftDetailOffer
    ) -> Optional[tuple[Optional[float], Optional[float]]]:
        if talentsoft_offer.geolocation:
            return (
                talentsoft_offer.geolocation.latitude,
                talentsoft_offer.geolocation.longitude,
            )
        if (
            talentsoft_offer.latitude is not None
            and talentsoft_offer.longitude is not None
        ):
            return talentsoft_offer.latitude, talentsoft_offer.longitude
        return None

    def _report_multiple_locations(
        self, talentsoft_offer: TalentsoftDetailOffer, source_id: Optional[str]
    ) -> None:
        # Reported, not raised: the offer keeps its first location
        multiple_lists = [
            name
            for name, values in (
                ("geographicalLocation", talentsoft_offer.geographicalLocation),
                ("country", talentsoft_offer.country),
                ("region", talentsoft_offer.region),
                ("department", talentsoft_offer.department),
            )
            if len(values) > 1
        ]
        if talentsoft_offer.locations:
            multiple_lists.append("locations")
        if multiple_lists:
            sentry_sdk.capture_exception(
                TalentsoftOfferWithSeveralLocations(
                    talentsoft_offer.reference, source_id, multiple_lists
                )
            )

    def _reject_misfiled_state_diploma(
        self,
        offer_block_1: TalentsoftDynamicField,
        talentsoft_offer: TalentsoftDetailOffer,
        source_id: Optional[str],
    ) -> None:
        received = offer_block_1.customCodeTable3
        offer_block_1.customCodeTable3 = state_diploma(received)
        if received is None or offer_block_1.customCodeTable3 is not None:
            return
        organisation = talentsoft_offer.organisation
        sentry_sdk.capture_exception(
            TalentsoftOfferWithMisfiledStateDiploma(
                reference=talentsoft_offer.reference,
                source_id=source_id,
                organisme_entity_code=organisation.entityCode if organisation else None,
                type=received.type,
                client_code=received.clientCode,
            )
        )

    def _map_localisation_from_arrays(
        self,
        areas: List,
        countries: List,
        regions: List,
        departments: List,
        talentsoft_offer: TalentsoftDetailOffer,
        transcoder: Optional[SourceTranscoder] = None,
        label: Optional[str] = None,
    ) -> Optional[Localisation]:
        country_code = countries[0].clientCode if countries else None
        region_code = regions[0].clientCode if regions else None
        department_code = departments[0].clientCode if departments else None

        if transcoder and country_code:
            country_code = transcoder.translate("pays", country_code) or country_code

        overseas_territory = (
            overseas_territory_for_country(country_code) if country_code else None
        )
        if overseas_territory is not None:
            department_code = overseas_territory.department.code
            # Placeholder: the overseas region is deduced from the department.
            region_code = "TOM"
            country_code = FRANCE

        if country_code and country_code != FRANCE:
            return self._map_localisation_abroad(
                areas, country_code, talentsoft_offer, label
            )

        if not country_code or not region_code:
            return None

        if transcoder:
            region_code = transcoder.translate("regions", region_code) or region_code
            if department_code:
                department_code = (
                    transcoder.translate("departements", department_code)
                    or department_code
                )

        insee_region_code = self._insee_region_code(region_code)
        insee_department_code = self._insee_department_code(
            department_code, insee_region_code, talentsoft_offer.reference
        )
        if insee_department_code is None:
            return None

        latitude, longitude = self._extract_coordinates(talentsoft_offer)
        try:
            department = Department(code=insee_department_code)
            area = zone_pour_departement(department)
            if area is None:
                return None
            region = overseas_region_for_department(department) or Region(
                code=insee_region_code
            )
            return Localisation(
                area=area,
                country=Country(country_code),
                region=region,
                department=department,
                label=label,
                latitude=latitude,
                longitude=longitude,
            )
        except (ValueError, ValidationError) as e:
            logger.warning(
                "Invalid localisation for region=%s department=%s: %s",
                region_code,
                department_code,
                e,
            )
            return None

    @staticmethod
    def _insee_region_code(region_code: str) -> str:
        if region_code.startswith("_TS_CO_Region_"):
            return region_code.replace("_TS_CO_Region_", "")
        if region_code.startswith("R"):
            return region_code.lstrip("R")
        return region_code

    @staticmethod
    def _insee_department_code(
        department_code: Optional[str], insee_region_code: str, reference: str
    ) -> Optional[str]:
        if department_code:
            return _TALENTSOFT_DEPARTMENT_CODES.get(department_code, department_code)

        try:
            region = Region(code=insee_region_code)
        except ValidationError:
            return None
        chef_lieu = chef_lieu_department_for_region(region)
        if chef_lieu is None:
            return None
        logger.info(
            "Offer %s has no department, using chef-lieu %s of region %s",
            reference,
            chef_lieu.code,
            insee_region_code,
        )
        return chef_lieu.code

    def _map_localisation_abroad(
        self,
        areas: List,
        country_code: str,
        talentsoft_offer: TalentsoftDetailOffer,
        label: Optional[str],
    ) -> Optional[Localisation]:
        area_code = areas[0].clientCode if areas else None
        area = _AREA_BY_TALENTSOFT_CODE.get(area_code) if area_code else None
        if area is None:
            logger.warning(
                "Unknown geographical area %s for country %s", area_code, country_code
            )
            return None

        # The organisation's coordinates are usually those of its head office
        # in France: only the offer's own coordinates are kept.
        offer_coordinates = self._extract_offer_coordinates(talentsoft_offer)
        latitude, longitude = offer_coordinates or (None, None)
        try:
            return Localisation(
                area=area,
                country=_country_adapter.validate_python(country_code),
                region=None,
                department=None,
                label=label,
                latitude=latitude,
                longitude=longitude,
            )
        except (ValueError, ValidationError) as e:
            logger.warning("Invalid localisation for country=%s: %s", country_code, e)
            return None

    def _map_specialisations(
        self,
        specialisations: List[TalentsoftCodedObject],
        transcoder: Optional[SourceTranscoder],
    ) -> List[str]:
        result = []
        for specialisation in specialisations:
            label = self._map_specialisation_label(
                specialisation.clientCode, transcoder
            )
            if label is not None:
                result.append(label)
        return result

    def _map_specialisation_label(
        self, client_code: str, transcoder: Optional[SourceTranscoder]
    ) -> Optional[str]:
        if client_code in _TALENTSOFT_TO_SPECIALISATIONS:
            return _TALENTSOFT_TO_SPECIALISATIONS[client_code]

        if transcoder:
            csplab_code = transcoder.translate("specialisations", client_code)
            if csplab_code is not None:
                if csplab_code not in _TALENTSOFT_TO_SPECIALISATIONS:
                    raise ValueError(
                        f"specialisations maps {client_code!r} to unknown "
                        f"specialisation {csplab_code!r}"
                    )
                return _TALENTSOFT_TO_SPECIALISATIONS[csplab_code]

        return None

    def _map_languages(
        self,
        languages: List[TalentsoftLanguage],
        transcoder: Optional[SourceTranscoder],
    ) -> List[Language]:
        result = []
        for lang in languages:
            if lang.languageName is None or lang.languageLevel is None:
                continue
            language_level = self._map_language_level(
                lang.languageLevel.clientCode, transcoder
            )
            if language_level is None:
                continue
            result.append(
                Language(
                    iso_code=lang.languageName.clientCode,
                    language_level=language_level,
                )
            )
        return result

    def _map_language_level(
        self, client_code: str, transcoder: Optional[SourceTranscoder]
    ) -> Optional[LanguageLevel]:
        if transcoder:
            translated_code = transcoder.translate("niveaux_de_langue", client_code)
            if translated_code is not None:
                if translated_code not in LanguageLevel.values:
                    raise ValueError(
                        f"niveaux_de_langue maps {client_code!r} to unknown "
                        f"LanguageLevel {translated_code!r}"
                    )
                return LanguageLevel(translated_code)

        if client_code not in LanguageLevel.values:
            return None
        return LanguageLevel(client_code)

    def _map_family_code(
        self, client_code: str, transcoder: Optional[SourceTranscoder]
    ) -> str:
        if transcoder:
            return transcoder.translate("metiers", client_code) or client_code
        return client_code

    def _map_organisme_entity_code(
        self, entity_code: str, transcoder: Optional[SourceTranscoder]
    ) -> str:
        if transcoder:
            return transcoder.translate("organisations", entity_code) or entity_code
        return entity_code

    def _parse_url(self, url_str: str) -> Optional[HttpUrl]:
        try:
            return HttpUrl(url_str)
        except Exception:
            return None

    def _parse_publication_date(self, date_str: str) -> datetime:
        return datetime.fromisoformat(date_str.replace("Z", "+00:00"))

    def _parse_optional_date(self, date_str: Optional[str]) -> Optional[datetime]:
        if not date_str:
            return None
        try:
            return datetime.fromisoformat(date_str.replace("Z", "+00:00"))
        except (ValueError, TypeError, AttributeError):
            return None

    def _parse_beginning_date(self, date_str: Optional[str]) -> Optional[LimitDate]:
        if not date_str:
            return None

        try:
            parsed_date = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
            return LimitDate(value=parsed_date)
        except (ValueError, TypeError, AttributeError):
            return None

    def _map_experience(
        self, client_code: str, transcoder: Optional[SourceTranscoder]
    ) -> Optional[ExperienceLevel]:
        if not transcoder:
            return None

        csplab_code = transcoder.translate("niveaux_d_experience", client_code)
        if not csplab_code:
            return None

        if csplab_code not in ExperienceLevel.values:
            raise ValueError(
                f"niveaux_d_experience maps {client_code!r} to unknown "
                f"ExperienceLevel {csplab_code!r}"
            )
        return ExperienceLevel(csplab_code)

    _EDUCATION_LEVEL_MAPPING: dict[str, int] = {
        "A": 1,
        "B": 2,
        "C": 3,
        "D": 4,
        "E": 5,
        "F": 6,
        "G": 7,
        "H": 8,
    }

    def _map_education_level(
        self, client_code: str, transcoder: Optional[SourceTranscoder]
    ) -> Optional[int]:
        if client_code in self._EDUCATION_LEVEL_MAPPING:
            return self._EDUCATION_LEVEL_MAPPING[client_code]

        if transcoder:
            csplab_code = transcoder.translate("niveaux_de_diplome", client_code)
            if csplab_code is not None:
                if csplab_code not in self._EDUCATION_LEVEL_MAPPING:
                    raise ValueError(
                        f"niveaux_de_diplome maps {client_code!r} to unknown "
                        f"education level {csplab_code!r}"
                    )
                return self._EDUCATION_LEVEL_MAPPING[csplab_code]

        return None

    def _parse_category(
        self,
        category_code: Optional[str],
        transcoder: Optional[SourceTranscoder] = None,
    ) -> Optional[Category]:
        if transcoder and category_code:
            category_code = (
                transcoder.translate("categories", category_code) or category_code
            )

        if category_code in ["CAT-AEF", "CAT-ESD", "CAT-ES"]:
            return Category.APLUS
        elif category_code == "CAT-A":
            return Category.A
        elif category_code == "CAT-B":
            return Category.B
        elif category_code == "CAT-C":
            return Category.C
        return None
