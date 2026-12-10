import json
from dataclasses import dataclass
from functools import cache
from typing import Any

from django.contrib.sessions.backends.base import SessionBase
from django.core.paginator import Page, Paginator
from django.http import QueryDict
from django.template.defaultfilters import date as format_date

from presentation.pages.stub_offers import OFFERS
from presentation.pages.views import (
    _DOMAINS,
    _OFFERS_PER_PAGE,
    _REGIONS,
    _VERSANTS,
    _matches,
    _normalize,
)

FAVORITES_SESSION_KEY = "favorites"
CANDIDATE_SESSION_KEY = "candidate_name"
SORTED_OFFERS = sorted(OFFERS, key=lambda offer: offer["since"], reverse=True)
DETAIL_MISSIONS = [
    "Assurer l'accueil, l'écoute et la prise en charge des usagers",
    "Participer à l'organisation et à la continuité du service",
    "Contribuer au travail d'équipe et au suivi des dossiers",
    "Rédiger les comptes rendus et assurer la traçabilité des actions",
]
DETAIL_PROFILE = [
    "Diplôme ou expérience en lien avec le poste",
    "Sens du service public, rigueur et capacité d'adaptation",
    "Goût du travail en équipe",
]


@dataclass(frozen=True)
class OffersFilters:
    query: str = ""
    location: str = ""
    domain: str = ""
    versant: str = ""
    telework: bool = False

    @classmethod
    def from_params(cls, params: QueryDict) -> "OffersFilters":
        return cls(
            query=params.get("q", "").strip(),
            location=params.get("lieu", ""),
            domain=params.get("domaine", ""),
            versant=params.get("structure", ""),
            telework=params.get("teletravail") == "1",
        )

    def accepts(self, offer: dict[str, Any]) -> bool:
        return (
            (not self.query or _matches(self.query, offer))
            and (not self.location or offer["region"] == self.location)
            and (not self.domain or offer["domain"] == self.domain)
            and (not self.versant or offer["versant"] == self.versant)
            and (not self.telework or offer["telework"])
        )


@dataclass(frozen=True)
class OffersSearch:
    filters: OffersFilters
    page: Page
    total: int
    page_query: str


def search_offers(params: QueryDict) -> OffersSearch:
    filters = OffersFilters.from_params(params)
    matching = [offer for offer in SORTED_OFFERS if filters.accepts(offer)]
    page = Paginator(matching, _OFFERS_PER_PAGE).get_page(params.get("page"))
    base_params = params.copy()
    base_params.pop("page", None)
    return OffersSearch(filters, page, len(matching), base_params.urlencode())


def list_context(params: QueryDict, session: SessionBase) -> dict[str, Any]:
    result = search_offers(params)
    return {
        "offers": result.page,
        "total": result.total,
        "page_query": result.page_query,
        "query": result.filters.query,
        "location": result.filters.location,
        "domain": result.filters.domain,
        "versant": result.filters.versant,
        "telework": result.filters.telework,
        "regions": _REGIONS,
        "domains": _DOMAINS,
        "versants": _VERSANTS,
        "favorites": favorites_of(session),
    }


def find_offer(offer_id: int) -> dict[str, Any] | None:
    return next((offer for offer in OFFERS if offer["id"] == offer_id), None)


def favorites_of(session: SessionBase) -> list[int]:
    return session.get(FAVORITES_SESSION_KEY, [])


def is_candidate_connected(session: SessionBase) -> bool:
    return bool(session.get(CANDIDATE_SESSION_KEY))


def toggle_favorite(session: SessionBase, offer_id: int) -> list[int]:
    favorites = favorites_of(session)
    if offer_id in favorites:
        favorites.remove(offer_id)
    else:
        favorites.append(offer_id)
    session[FAVORITES_SESSION_KEY] = favorites
    return favorites


@cache
def offers_json() -> bytes:
    payload = [
        {
            "id": offer["id"],
            "title": offer["title"],
            "domain": offer["domain"],
            "region": offer["region"],
            "place": offer["place"],
            "versant": offer["versant"],
            "badge": offer["badge"],
            "employer": offer["employer"],
            "since": offer["since"].isoformat(),
            "since_label": format_date(offer["since"], "j F Y"),
            "telework": offer["telework"],
            "haystack": _normalize(f"{offer['title']} {offer['domain']}"),
        }
        for offer in SORTED_OFFERS
    ]
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode()
