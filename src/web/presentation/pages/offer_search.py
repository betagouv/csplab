import math
import re
import unicodedata
from dataclasses import dataclass
from itertools import groupby

from django.http import QueryDict

from presentation.pages import stub_employers
from presentation.pages.stub_offers import OFFERS
from presentation.pages.stub_places import PLACE_COORDINATES
from presentation.pages.stub_skills import OFFER_SKILLS, SKILLS, match_percent

DISTANCES_KM = [5, 10, 20, 30, 40, 50, 100]
_EARTH_RADIUS_KM = 6371.0
_SUGGESTIONS_LIMIT = 8

STRUCTURES: list[dict] = stub_employers.STRUCTURES
STRUCTURES_BY_ID = {structure["id"]: structure for structure in STRUCTURES}


def normalize(text: str) -> str:
    text = re.sub(r"\((e|s|es)\)", "", text.lower())
    decomposed = unicodedata.normalize("NFD", text)
    return "".join(c for c in decomposed if not unicodedata.combining(c))


def distance_km(origin: tuple[float, float], target: tuple[float, float]) -> float:
    lat1, lon1 = map(math.radians, origin)
    lat2, lon2 = map(math.radians, target)
    half_chord = (
        math.sin((lat2 - lat1) / 2) ** 2
        + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    )
    return 2 * _EARTH_RADIUS_KM * math.asin(math.sqrt(half_chord))


def _float(value: str | None) -> float | None:
    try:
        return float(value) if value else None
    except ValueError:
        return None


def _int(value: str | None) -> int | None:
    return int(value) if value and value.isdigit() else None


@dataclass(frozen=True)
class OfferSearch:
    query: str = ""
    region: str = ""
    domain: str = ""
    versant: str = ""
    telework: bool = False
    employer: dict | None = None
    position: tuple[float, float] | None = None
    distance: int | None = None
    sort_by_match: bool = False
    profile: tuple[str, ...] = ()

    @classmethod
    def from_params(cls, params: QueryDict) -> "OfferSearch":
        latitude = _float(params.get("lat"))
        longitude = _float(params.get("lon"))
        distance = _int(params.get("distance"))
        employer_id = _int(params.get("employeur"))
        return cls(
            query=params.get("q", "").strip(),
            region=params.get("region", ""),
            domain=params.get("domaine", ""),
            versant=params.get("versant", ""),
            telework=params.get("teletravail") == "1",
            employer=STRUCTURES_BY_ID.get(employer_id) if employer_id else None,
            position=(
                (latitude, longitude)
                if latitude is not None and longitude is not None
                else None
            ),
            distance=distance if distance in DISTANCES_KM else None,
            sort_by_match=params.get("tri") == "correspondance",
            profile=tuple(
                slug for slug in params.get("profil", "").split(",") if slug in SKILLS
            ),
        )

    def _matches_query(self, offer: dict) -> bool:
        haystack = normalize(f"{offer['title']} {offer['domain']}")
        return all(
            word.rstrip("es") in haystack for word in normalize(self.query).split()
        )

    def _is_near(self, offer: dict) -> bool:
        if self.position is None or self.distance is None:
            return True
        place = PLACE_COORDINATES.get(offer["place"])
        return place is not None and distance_km(self.position, place) <= self.distance

    def matches(self, offer: dict) -> bool:
        return (
            (not self.query or self._matches_query(offer))
            and (not self.region or offer["region"] == self.region)
            and (not self.domain or offer["domain"] == self.domain)
            and (not self.versant or offer["versant"] == self.versant)
            and (not self.telework or offer["telework"])
            and (not self.employer or offer["employer"] == self.employer["name"])
            and self._is_near(offer)
        )

    def results(self) -> list[dict]:
        offers = [
            offer
            for offer in sorted(OFFERS, key=lambda o: o["since"], reverse=True)
            if self.matches(offer)
        ]
        if self.sort_by_match:
            offers.sort(
                key=lambda o: match_percent(self.profile, OFFER_SKILLS[o["id"]]),
                reverse=True,
            )
        return offers


def suggest_employers(text: str) -> list[dict]:
    words = normalize(text).split()
    if not words:
        return []
    matches = [
        structure
        for structure in STRUCTURES
        if all(word in normalize(structure["name"]) for word in words)
    ]
    prefix = normalize(text)
    matches.sort(key=lambda s: (not normalize(s["name"]).startswith(prefix), s["name"]))
    return matches[:_SUGGESTIONS_LIMIT]


def structure_tree() -> list[dict]:
    return [
        {
            "name": versant,
            "types": [
                {"name": kind, "count": len(list(items))}
                for kind, items in groupby(structures, key=lambda s: s["type"])
            ],
        }
        for versant, structures in groupby(STRUCTURES, key=lambda s: s["versant"])
    ]


def structures_of(versant: str, kind: str) -> list[dict]:
    return [s for s in STRUCTURES if s["versant"] == versant and s["type"] == kind]
