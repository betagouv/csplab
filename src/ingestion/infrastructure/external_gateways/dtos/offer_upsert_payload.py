from __future__ import annotations

from datetime import datetime, timedelta
from typing import Optional

from pydantic import BaseModel, HttpUrl, model_serializer
from referentiel.value_objects.language import Language

from domain.entities.offer import Offer
from domain.value_objects.contact import Contact


def _text(value: Optional[str]) -> Optional[str]:
    # The web API rejects a blank text: send null instead.
    return value if value and value.strip() else None


def _has_value(value: object) -> bool:
    if isinstance(value, str):
        return bool(value.strip())
    return value is not None and value != []


class IdentificationPayload(BaseModel):
    reference: str
    versant: Optional[str]


class OrganisationPayload(BaseModel):
    nom: str
    siret: Optional[str] = None
    talentsoft_organisme_entity_code: Optional[str] = None


class ProfessionPayload(BaseModel):
    referentiel: str = "RMFPv2"
    domaine: Optional[str] = None
    metier: str

    @model_serializer
    def serialize(self) -> dict:
        return {k: v for k, v in self.__dict__.items() if v is not None}


class DescriptionPayload(BaseModel):
    mission: Optional[str] = None
    profil: Optional[str] = None
    employeur: Optional[str] = None
    conditions_exercice: Optional[str] = None
    descriptif_service: Optional[str] = None
    complements: Optional[str] = None


class LocalisationItemPayload(BaseModel):
    zone_geographique: str
    pays: str
    region: Optional[str]
    departement: Optional[str]
    localisation_label: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class PublicationPayload(BaseModel):
    debut_publication: datetime
    fin_publication: datetime
    fin_candidature: Optional[datetime] = None
    debut_vacance_poste: Optional[datetime] = None


class LanguagePayload(BaseModel):
    iso_code: str
    niveau: str

    @classmethod
    def from_language(cls, language: Language) -> LanguagePayload:
        return cls(iso_code=language.iso_code, niveau=str(language.language_level))


class CriteresPayload(BaseModel):
    diplome_niveau: Optional[int] = None
    experience: Optional[str] = None
    specialisations: list[str] = []
    diplome: Optional[str] = None
    documents_requis: list[str] = []
    competences_requises: Optional[str] = None
    langues: list[LanguagePayload] = []

    @model_serializer
    def serialize(self) -> dict:
        return {k: v for k, v in self.__dict__.items() if _has_value(v)}


class ConditionsPayload(BaseModel):
    temps_travail: str
    lieu_de_travail: str
    management: Optional[str] = None
    duree_contrat: Optional[str] = None
    debut_contrat: Optional[datetime] = None
    bases_legales: Optional[str] = None
    note_ouverture_poste_url: Optional[HttpUrl] = None

    @model_serializer
    def serialize(self) -> dict:
        return {k: v for k, v in self.__dict__.items() if _has_value(v)}


class ContactPayload(BaseModel):
    role: str
    texte: str
    emails: Optional[list[str]] = None

    @classmethod
    def from_contact(cls, contact: Contact) -> ContactPayload:
        return cls(
            role=contact.role.value, texte=contact.text, emails=contact.emails or None
        )


class OfferUpsertPayload(BaseModel):
    identification: IdentificationPayload
    titre: str
    organisation: OrganisationPayload
    url_offre: Optional[HttpUrl] = None
    url_candidature: Optional[HttpUrl] = None
    email_candidature: Optional[str] = None
    profession: ProfessionPayload
    categories: list[str] = []
    nature_offre: Optional[str] = None
    type_contrat: Optional[str] = None
    vacance_poste: Optional[str] = None
    description: DescriptionPayload
    localisation: Optional[list[LocalisationItemPayload]] = None
    criteres: Optional[CriteresPayload] = None
    conditions: Optional[ConditionsPayload] = None
    contacts: Optional[list[ContactPayload]] = None
    publication: PublicationPayload

    @classmethod
    def from_offer(
        cls, offer: Offer, metiers_multi_domaines: set[str]
    ) -> OfferUpsertPayload:
        fin_publication = (
            offer.end_publication_date
            or (offer.beginning_date.value if offer.beginning_date else None)
            or offer.publication_date + timedelta(days=365)
        )

        localisation = None
        if offer.localisation:
            localisation = [
                LocalisationItemPayload(
                    zone_geographique=offer.localisation.area.value,
                    pays=str(offer.localisation.country),
                    region=offer.localisation.region.code
                    if offer.localisation.region
                    else None,
                    departement=offer.localisation.department.code
                    if offer.localisation.department
                    else None,
                    localisation_label=_text(offer.localisation.label),
                    latitude=offer.localisation.latitude,
                    longitude=offer.localisation.longitude,
                )
            ]

        contacts = [ContactPayload.from_contact(contact) for contact in offer.contacts]
        family_code = offer.family_code or ""

        return cls(
            identification=IdentificationPayload(
                reference=offer.reference,
                versant=offer.verse.value if offer.verse else None,
            ),
            titre=offer.title,
            organisation=OrganisationPayload(
                nom=offer.organization,
                talentsoft_organisme_entity_code=_text(
                    offer.talentsoft_organisme_entity_code
                ),
            ),
            url_offre=offer.offer_url,
            url_candidature=offer.application_url,
            email_candidature=_text(offer.application_email),
            profession=ProfessionPayload(
                domaine=family_code[2:5]
                if family_code in metiers_multi_domaines
                else None,
                metier=family_code,
            ),
            categories=[offer.category.value] if offer.category else [],
            nature_offre=offer.offer_nature.value if offer.offer_nature else None,
            type_contrat=offer.contract_kind.name if offer.contract_kind else None,
            vacance_poste=offer.job_vacancy.name if offer.job_vacancy else None,
            description=DescriptionPayload(
                mission=_text(offer.mission),
                profil=_text(offer.profile),
                employeur=_text(offer.employer_description),
                conditions_exercice=_text(offer.exercise_conditions),
                descriptif_service=_text(offer.service_description),
                complements=_text(offer.complements),
            ),
            localisation=localisation,
            criteres=CriteresPayload(
                diplome_niveau=offer.education_level,
                experience=offer.experience.name if offer.experience else None,
                specialisations=offer.specialisations,
                diplome=offer.diploma,
                documents_requis=[
                    document.name for document in offer.required_documents
                ],
                competences_requises=offer.required_skills,
                langues=[
                    LanguagePayload.from_language(lang) for lang in offer.languages
                ],
            )
            if offer.education_level
            or offer.experience
            or _text(offer.diploma)
            or offer.specialisations
            or offer.languages
            or _text(offer.required_skills)
            or offer.required_documents
            else None,
            conditions=ConditionsPayload(
                temps_travail=offer.working_time.name,
                lieu_de_travail=offer.working_place.name,
                management=offer.management.name if offer.management else None,
                duree_contrat=offer.contract_duration,
                debut_contrat=offer.beginning_date.value
                if offer.beginning_date
                else None,
                bases_legales=offer.legal_basis,
                note_ouverture_poste_url=offer.vacancy_notice_url,
            ),
            contacts=contacts or None,
            publication=PublicationPayload(
                debut_publication=offer.publication_date,
                fin_publication=fin_publication,
                fin_candidature=offer.application_deadline,
                debut_vacance_poste=offer.beginning_date.value
                if offer.beginning_date
                else None,
            ),
        )
