import re

import pytest
from playwright.sync_api import ConsoleMessage, Error, Locator, Page, expect

from presentation.pages.stub_offers import OFFERS
from presentation.pages.stub_skills import OFFER_SKILLS, SKILLS, match_percent
from tests.presentation.pages.e2e.offers_page import field
from tests.utils.axe import assert_no_axe_violations

TEAMWORK = "Travail en équipe"
WEB_DEVELOPMENT = "Développement web"
DATABASES = "Bases de données"
SKILL_SLUGS = {label: slug for slug, label in SKILLS.items()}
OFFERS_BY_ID = {offer["id"]: offer for offer in OFFERS}
COMPARISON_LIMIT = 3
SORT_POLLS = 50


def open_profile(page: Page) -> None:
    page.get_by_role("button", name="Mon profil").click()


def skill(page: Page, label: str) -> Locator:
    return page.get_by_role("checkbox", name=label, exact=True)


def toggle(checkbox: Locator, *, checked: bool = True) -> None:
    expect(checkbox).to_be_visible()
    expect(checkbox).to_be_checked(checked=not checked)
    # The DSFR draws the box on the label, which receives the pointer.
    checkbox.dispatch_event("click")
    expect(checkbox).to_be_checked(checked=checked)


def expected_match(labels: list[str], offer_id: int) -> int:
    slugs = [SKILL_SLUGS[label] for label in labels]
    return match_percent(slugs, OFFER_SKILLS[offer_id])


def match_text(percent: int) -> re.Pattern[str]:
    return re.compile(rf"Correspondance\s*:\s*{percent}\s*%")


def sort_by_match(page: Page, profile: list[str]) -> None:
    toggle(page.get_by_role("checkbox", name="Trier par correspondance"))
    best = max(expected_match(profile, offer["id"]) for offer in OFFERS)
    for _ in range(SORT_POLLS):
        percents = [expected_match(profile, i) for i in visible_offer_ids(page)]
        if percents[0] == best and percents == sorted(percents, reverse=True):
            return
        page.wait_for_timeout(100)
    pytest.fail(f"cards are not sorted by match: {percents}")


def offer_links(page: Page) -> Locator:
    return page.get_by_role("heading", level=3).get_by_role("link")


def visible_offer_ids(page: Page) -> list[int]:
    expect(offer_links(page).first).to_be_visible()
    hrefs = offer_links(page).evaluate_all(
        "links => links.map(link => link.getAttribute('href'))"
    )
    return [int(href.rstrip("/").rsplit("/", 1)[1]) for href in hrefs]


def distinct_titles(offer_ids: list[int], count: int) -> list[int]:
    chosen: list[int] = []
    for offer_id in offer_ids:
        titles = {OFFERS_BY_ID[other]["title"] for other in chosen}
        if OFFERS_BY_ID[offer_id]["title"] not in titles:
            chosen.append(offer_id)
    return chosen[:count]


def card(page: Page, offer_id: int) -> Locator:
    return page.get_by_role("listitem").filter(
        has=page.locator(f'a[href$="/offres/{offer_id}"]')
    )


def compare_button(page: Page, offer_id: int) -> Locator:
    return card(page, offer_id).get_by_role("button", name=re.compile(r"^Comparer"))


def counter(page: Page, count: int) -> Locator:
    return page.get_by_role("button", name=f"Comparer ({count})", exact=True)


def announcement(page: Page, text: re.Pattern[str]) -> Locator:
    return page.get_by_role("status").filter(has_text=text)


def add_to_comparison(page: Page, offer_id: int, count: int) -> None:
    compare_button(page, offer_id).click()
    expect(compare_button(page, offer_id)).to_have_attribute("aria-pressed", "true")
    expect(counter(page, count)).to_be_visible()


def comparison(page: Page) -> Locator:
    return page.get_by_role("dialog", name="Comparaison")


def compared_offer(page: Page, offer_id: int) -> Locator:
    return (
        comparison(page)
        .get_by_role("listitem")
        .filter(has=page.get_by_role("heading", name=OFFERS_BY_ID[offer_id]["title"]))
    )


@pytest.mark.e2e
class TestProfileMatch:
    def test_checking_a_skill_updates_the_match_of_visible_cards(
        self, page: Page, offers_url: str
    ) -> None:
        page.goto(offers_url)
        open_profile(page)

        checked: list[str] = []
        for label in (TEAMWORK, WEB_DEVELOPMENT):
            toggle(skill(page, label))
            checked.append(label)
            for offer_id in visible_offer_ids(page):
                expect(card(page, offer_id)).to_contain_text(
                    match_text(expected_match(checked, offer_id))
                )

    def test_sort_by_match_puts_the_best_matches_first(
        self, page: Page, offers_url: str
    ) -> None:
        page.goto(offers_url)
        open_profile(page)
        toggle(skill(page, WEB_DEVELOPMENT))
        toggle(skill(page, DATABASES))
        profile = [WEB_DEVELOPMENT, DATABASES]
        best = max(expected_match(profile, offer["id"]) for offer in OFFERS)

        sort_by_match(page, profile)

        first = visible_offer_ids(page)[0]
        expect(card(page, first)).to_contain_text(match_text(best))


@pytest.mark.e2e
class TestComparisonSelection:
    def test_compare_adds_offers_up_to_three(self, page: Page, offers_url: str) -> None:
        page.goto(offers_url)
        expect(counter(page, 0)).to_be_visible()
        first, second, third, fourth = visible_offer_ids(page)[:4]

        compare_button(page, first).focus()
        page.keyboard.press("Enter")
        expect(compare_button(page, first)).to_have_attribute("aria-pressed", "true")
        expect(counter(page, 1)).to_be_visible()
        expect(compare_button(page, first)).to_be_focused()

        add_to_comparison(page, second, 2)
        add_to_comparison(page, third, COMPARISON_LIMIT)

        compare_button(page, fourth).click()

        expect(announcement(page, re.compile("trois offres"))).to_have_count(1)
        expect(counter(page, COMPARISON_LIMIT)).to_be_visible()
        expect(compare_button(page, fourth)).to_have_attribute("aria-pressed", "false")

    def test_selection_holds_across_pages_and_filters(
        self, page: Page, offers_url: str
    ) -> None:
        page.goto(offers_url)
        newest = visible_offer_ids(page)[0]
        add_to_comparison(page, newest, 1)

        page.get_by_role("link", name="Page suivante").first.click()
        expect(page).to_have_url(re.compile(r"[?&]page=2"))
        expect(counter(page, 1)).to_be_visible()
        add_to_comparison(page, visible_offer_ids(page)[0], 2)

        page.get_by_role("link", name="Page précédente").first.click()
        expect(page).not_to_have_url(re.compile(r"[?&]page=2"))
        expect(compare_button(page, newest)).to_have_attribute("aria-pressed", "true")

        field(page, "Domaine").select_option(OFFERS_BY_ID[newest]["domain"])
        expect(page).to_have_url(re.compile(r"[?&]domaine="))
        expect(counter(page, 2)).to_be_visible()
        expect(compare_button(page, newest)).to_have_attribute("aria-pressed", "true")


@pytest.mark.e2e
class TestComparisonPanel:
    def test_panel_shows_the_selection_and_removing_updates_card_and_counter(
        self, page: Page, offers_url: str
    ) -> None:
        page.goto(offers_url)
        open_profile(page)
        toggle(skill(page, TEAMWORK))
        chosen = distinct_titles(visible_offer_ids(page), COMPARISON_LIMIT)
        for count, offer_id in enumerate(chosen, start=1):
            add_to_comparison(page, offer_id, count)

        counter(page, COMPARISON_LIMIT).click()

        expect(comparison(page)).to_be_visible()
        for offer_id in chosen:
            expect(compared_offer(page, offer_id)).to_contain_text(
                match_text(expected_match([TEAMWORK], offer_id))
            )

        removed = chosen[1]
        compared_offer(page, removed).get_by_role(
            "button", name=re.compile("^Retirer")
        ).click()

        expect(compared_offer(page, removed)).to_have_count(0)
        expect(compared_offer(page, chosen[0])).to_be_visible()
        expect(counter(page, 2)).to_have_count(1)
        expect(compare_button(page, removed)).to_have_attribute("aria-pressed", "false")
        expect(announcement(page, re.compile("retirée", re.I))).to_have_count(1)


@pytest.mark.e2e
class TestProfilePersistence:
    def test_profile_and_selection_survive_a_reload(
        self, page: Page, offers_url: str
    ) -> None:
        page.goto(offers_url)
        open_profile(page)
        toggle(skill(page, TEAMWORK))
        first, second = visible_offer_ids(page)[:2]
        add_to_comparison(page, first, 1)
        add_to_comparison(page, second, 2)

        page.reload()

        expect(counter(page, 2)).to_be_visible()
        expect(compare_button(page, first)).to_have_attribute("aria-pressed", "true")
        expect(card(page, first)).to_contain_text(
            match_text(expected_match([TEAMWORK], first))
        )
        open_profile(page)
        expect(skill(page, TEAMWORK)).to_be_checked()


@pytest.mark.e2e
class TestProfileAnnouncements:
    def test_match_and_counter_changes_are_announced(
        self, page: Page, offers_url: str
    ) -> None:
        page.goto(offers_url)
        open_profile(page)

        toggle(skill(page, TEAMWORK))
        expect(announcement(page, re.compile("correspondance", re.I))).to_have_count(1)

        compare_button(page, visible_offer_ids(page)[0]).click()
        expect(announcement(page, re.compile("ajoutée", re.I))).to_have_count(1)


@pytest.mark.e2e
class TestProfileWithoutErrors:
    def test_every_gesture_runs_without_csp_violation_or_page_error(
        self, page: Page, offers_url: str
    ) -> None:
        errors: list[str] = []

        def collect(message: ConsoleMessage) -> None:
            if message.type == "error" or "Content Security Policy" in message.text:
                errors.append(message.text)

        def collect_page_error(error: Error) -> None:
            errors.append(str(error))

        page.on("console", collect)
        page.on("pageerror", collect_page_error)

        page.goto(offers_url)
        open_profile(page)
        toggle(skill(page, TEAMWORK))
        sort_by_match(page, [TEAMWORK])
        first, second = visible_offer_ids(page)[:2]
        add_to_comparison(page, first, 1)
        add_to_comparison(page, second, 2)
        page.get_by_role("link", name="Page suivante").first.click()
        expect(page).to_have_url(re.compile(r"[?&]page=2"))
        counter(page, 2).click()
        compared_offer(page, first).get_by_role(
            "button", name=re.compile("^Retirer")
        ).click()
        expect(counter(page, 1)).to_have_count(1)
        page.keyboard.press("Escape")
        expect(comparison(page)).to_be_hidden()
        toggle(skill(page, TEAMWORK), checked=False)
        expect(announcement(page, re.compile("correspondance", re.I))).to_have_count(1)

        assert errors == []


@pytest.mark.accessibility
class TestProfileAccessibility:
    def test_open_profile_has_no_violations(self, page: Page, offers_url: str) -> None:
        page.goto(offers_url)
        open_profile(page)
        toggle(skill(page, TEAMWORK))
        newest = visible_offer_ids(page)[0]
        expect(card(page, newest)).to_contain_text(
            match_text(expected_match([TEAMWORK], newest))
        )
        assert_no_axe_violations(page)

    def test_open_comparison_has_no_violations(
        self, page: Page, offers_url: str
    ) -> None:
        page.goto(offers_url)
        open_profile(page)
        toggle(skill(page, TEAMWORK))
        first, second = distinct_titles(visible_offer_ids(page), 2)
        add_to_comparison(page, first, 1)
        add_to_comparison(page, second, 2)

        counter(page, 2).click()

        expect(comparison(page)).to_be_visible()
        page.evaluate(
            "Promise.all(document.getAnimations().map(animation => animation.finished))"
        )
        assert_no_axe_violations(page)
