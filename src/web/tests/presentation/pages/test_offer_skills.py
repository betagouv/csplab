import pytest

from presentation.pages.stub_offers import OFFERS
from presentation.pages.stub_skills import OFFER_SKILLS, SKILLS, match_percent

SKILL_COUNT = 30
MIN_SKILLS_PER_OFFER = 3
MAX_SKILLS_PER_OFFER = 6


def test_every_offer_has_three_to_six_known_skills():
    assert len(SKILLS) == SKILL_COUNT
    assert set(OFFER_SKILLS) == {offer["id"] for offer in OFFERS}
    for skills in OFFER_SKILLS.values():
        assert MIN_SKILLS_PER_OFFER <= len(skills) <= MAX_SKILLS_PER_OFFER
        assert len(set(skills)) == len(skills)
        assert set(skills) <= set(SKILLS)


@pytest.mark.parametrize(
    ("profile", "offer_skills", "expected"),
    [
        ([], ("a", "b", "c"), 0),
        (["a", "z"], ("a", "b", "c"), 33),
        (["a", "b", "c", "d"], ("a", "b", "c"), 100),
        (["a"], (), 0),
    ],
)
def test_match_percent_is_the_share_of_offer_skills_in_the_profile(
    profile, offer_skills, expected
):
    assert match_percent(profile, offer_skills) == expected
