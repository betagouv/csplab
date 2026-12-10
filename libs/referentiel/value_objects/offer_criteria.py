from dataclasses import dataclass, field
from typing import Optional

from referentiel.value_objects.diploma import Diploma
from referentiel.value_objects.experience_level import ExperienceLevel
from referentiel.value_objects.language_level import LanguageLevel
from referentiel.value_objects.required_document import RequiredDocument


@dataclass(frozen=True)
class OfferLanguage:
    iso_code: str
    level: LanguageLevel

    def to_dict(self) -> dict:
        return {"iso_code": self.iso_code, "niveau": self.level.name}

    @classmethod
    def from_dict(cls, data: dict) -> "OfferLanguage":
        return cls(iso_code=data["iso_code"], level=LanguageLevel[data["niveau"]])


@dataclass(frozen=True)
class OfferCriteria:
    diploma_level: Optional[Diploma] = None
    diploma: Optional[str] = None
    experience_level: Optional[ExperienceLevel] = None
    specialisations: list[str] = field(default_factory=list)
    documents_requis: list[RequiredDocument] = field(default_factory=list)
    documents_optionnels: list[RequiredDocument] = field(default_factory=list)
    competences_requises: Optional[str] = None
    languages: list[OfferLanguage] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "diplome_niveau": self.diploma_level.value if self.diploma_level else None,
            "diplome": self.diploma,
            "experience": self.experience_level.name if self.experience_level else None,
            "specialisations": self.specialisations,
            "documents_requis": [document.name for document in self.documents_requis],
            "documents_optionnels": [
                document.name for document in self.documents_optionnels
            ],
            "competences_requises": self.competences_requises,
            "langues": [langue.to_dict() for langue in self.languages],
        }

    @classmethod
    def from_dict(cls, data: Optional[dict]) -> Optional["OfferCriteria"]:
        if not data:
            return None

        diplome_niveau = data.get("diplome_niveau")
        experience = data.get("experience")

        return cls(
            diploma_level=Diploma(diplome_niveau)
            if diplome_niveau is not None
            else None,
            diploma=data.get("diplome") or None,
            experience_level=ExperienceLevel[experience] if experience else None,
            specialisations=list(data.get("specialisations") or []),
            documents_requis=[
                RequiredDocument[document]
                for document in data.get("documents_requis") or []
            ],
            documents_optionnels=[
                RequiredDocument[document]
                for document in data.get("documents_optionnels") or []
            ],
            competences_requises=_competences_requises(
                data.get("competences_requises")
            ),
            languages=[
                OfferLanguage.from_dict(langue) for langue in data.get("langues") or []
            ],
        )


def _competences_requises(value: str | list[str] | None) -> Optional[str]:
    # Stored as a list of texts before #2152.
    if isinstance(value, list):
        value = "\n".join(value)
    return value or None
