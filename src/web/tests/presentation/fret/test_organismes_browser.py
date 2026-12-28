import pytest
from django.urls import reverse
from playwright.sync_api import Page, expect

from infrastructure.factories.identite.organisme_django_factory import (
    OrganismeDjangoFactory,
)
from tests.utils.axe import assert_no_axe_violations


@pytest.fixture
def organismes_page(page: Page, live_server):
    ministry = OrganismeDjangoFactory(nom="Ministère", referentiel="DILA")
    OrganismeDjangoFactory(nom="Archives", referentiel="DILA", parent_id=ministry.id)
    page.goto(f"{live_server.url}{reverse('fret:organismes')}")
    return page


@pytest.mark.e2e
def test_results_follow_the_filters_without_submitting(organismes_page):
    expect(organismes_page.get_by_role("heading", level=2)).to_have_text("2 organismes")

    organismes_page.get_by_label("Nom").press_sequentially("archives")

    expect(organismes_page.get_by_role("heading", level=2)).to_have_text("1 organisme")
    expect(organismes_page.get_by_role("status")).to_have_text("1 organisme")
    assert "name=archives" in organismes_page.url


@pytest.mark.e2e
def test_mobile_menu_leads_to_organismes(page: Page, live_server):
    page.set_viewport_size({"width": 390, "height": 844})
    page.goto(f"{live_server.url}{reverse('fret:home')}")

    page.get_by_role("button", name="Menu", exact=True).click()
    page.get_by_role("navigation", name="Menu principal").get_by_role(
        "link", name="Organismes"
    ).click()

    expect(page).to_have_url(f"{live_server.url}{reverse('fret:organismes')}")


@pytest.mark.accessibility
def test_home_has_no_axe_violation(page: Page, live_server):
    page.goto(f"{live_server.url}{reverse('fret:home')}")
    assert_no_axe_violations(page)


@pytest.mark.accessibility
def test_page_has_no_axe_violation(organismes_page):
    assert_no_axe_violations(organismes_page)
