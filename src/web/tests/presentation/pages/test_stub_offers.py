import importlib.util
from collections import Counter
from http import HTTPStatus

import pytest
from django.test import Client
from django.urls import reverse

from presentation.pages.stub_offers import OFFERS

OFFER_COUNT = 500
OFFERS_PER_PAGE = 10
MIN_PER_FILTER_VALUE = 50
MIN_DISTINCT_TITLE_EMPLOYER_PAIRS = 100
DOMAINS = {
    "Médical et paramédical",
    "Social, enfance et famille",
    "Administration et gestion",
    "Numérique et systèmes d'information",
    "Éducation et formation",
}
VERSANTS = {
    "Fonction publique Hospitalière",
    "Fonction publique Territoriale",
    "Fonction publique de l'État",
}


def test_the_stub_has_five_hundred_offers_with_unique_ids():
    assert len(OFFERS) == OFFER_COUNT
    assert sorted(offer["id"] for offer in OFFERS) == list(range(OFFER_COUNT))


def test_the_stub_is_the_same_each_time_it_is_loaded():
    spec = importlib.util.spec_from_file_location(
        "stub_offers_second_load",
        importlib.import_module("presentation.pages.stub_offers").__file__,
    )
    assert spec and spec.loader
    second = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(second)

    assert second.OFFERS == OFFERS


def test_every_filter_value_is_used_by_many_offers():
    domains = Counter(offer["domain"] for offer in OFFERS)
    versants = Counter(offer["versant"] for offer in OFFERS)

    assert set(domains) == DOMAINS
    assert set(versants) == VERSANTS
    assert min(domains.values()) >= MIN_PER_FILTER_VALUE
    assert min(versants.values()) >= MIN_PER_FILTER_VALUE


def test_offers_are_varied_enough_not_to_repeat_eight_combinations():
    pairs = {(offer["title"], offer["employer"]) for offer in OFFERS}

    assert len(pairs) >= MIN_DISTINCT_TITLE_EMPLOYER_PAIRS


def test_every_region_of_the_offers_is_a_filter_choice(db, client: Client):
    response = client.get(reverse("pages:offers"))

    assert {offer["region"] for offer in OFFERS} <= set(response.context["regions"])


@pytest.mark.parametrize(
    ("params", "total"),
    [
        ({}, 500),
        ({"q": "infirmier"}, 46),
        ({"q": "infirmier", "lieu": "Nouvelle-Aquitaine"}, 9),
        ({"q": "projet"}, 21),
        ({"teletravail": "1"}, 117),
        ({"q": "projet", "teletravail": "1"}, 11),
        ({"q": "projet", "teletravail": "1", "lieu": "Île-de-France"}, 1),
        ({"q": "zzzzzz"}, 0),
    ],
)
def test_the_search_path_of_the_comparison_gives_known_totals(
    db, client: Client, params, total
):
    response = client.get(reverse("pages:offers"), params)

    assert response.status_code == HTTPStatus.OK
    assert response.context["total"] == total


def test_the_unfiltered_list_has_fifty_pages_of_ten(db, client: Client):
    response = client.get(reverse("pages:offers"), {"page": 50})

    assert (
        response.context["offers"].paginator.num_pages == OFFER_COUNT // OFFERS_PER_PAGE
    )
    assert len(response.context["offers"]) == OFFERS_PER_PAGE
