from django.contrib.sessions.backends.base import SessionBase

from presentation.pages.stub_offers import OFFERS
from presentation.pages.stub_skills import OFFER_SKILLS, SKILLS, match_percent

COMPARISON_LIMIT = 3
_PROFILE_KEY = "profile_skills"
_COMPARISON_KEY = "comparison"
_OFFER_IDS = {offer["id"] for offer in OFFERS}


def profile_skills(session: SessionBase) -> list[str]:
    return [slug for slug in session.get(_PROFILE_KEY, []) if slug in SKILLS]


def save_profile(session: SessionBase, slugs: list[str]) -> list[str]:
    chosen = set(slugs)
    session[_PROFILE_KEY] = [slug for slug in SKILLS if slug in chosen]
    return session[_PROFILE_KEY]


def compared_ids(session: SessionBase) -> list[int]:
    return [i for i in session.get(_COMPARISON_KEY, []) if i in _OFFER_IDS]


def add_to_comparison(session: SessionBase, offer_id: int) -> bool:
    selection = compared_ids(session)
    if offer_id in selection:
        return True
    if len(selection) >= COMPARISON_LIMIT:
        return False
    session[_COMPARISON_KEY] = [*selection, offer_id]
    return True


def remove_from_comparison(session: SessionBase, offer_id: int) -> None:
    session[_COMPARISON_KEY] = [i for i in compared_ids(session) if i != offer_id]


def with_match(offer: dict, profile: list[str]) -> dict:
    skills = OFFER_SKILLS[offer["id"]]
    return {
        **offer,
        "match": match_percent(profile, skills),
        "skills": [
            {"label": SKILLS[slug], "in_profile": slug in profile} for slug in skills
        ],
    }
