from http import HTTPStatus

from django.test import Client
from django.urls import reverse

from presentation.pages.offer_search import STRUCTURES_BY_ID
from presentation.pages.stub_offers import OFFERS


class TestOffersView:
    def test_lists_every_offer(self, db, client: Client):
        response = client.get(reverse("pages:offers"))

        assert response.status_code == HTTPStatus.OK
        assert response.context["total"] == len(OFFERS)

    def test_filters_by_domain(self, db, client: Client):
        domain = "Médical et paramédical"

        response = client.get(reverse("pages:offers"), {"domaine": domain})

        expected = sum(offer["domain"] == domain for offer in OFFERS)
        assert response.context["total"] == expected
        assert all(offer["domain"] == domain for offer in response.context["offers"])

    def test_filters_by_distance_around_a_position(self, db, client: Client):
        response = client.get(
            reverse("pages:offers"),
            {"lat": "44.84", "lon": "-0.58", "distance": "50"},
        )

        expected = sum(offer["place"] == "Gironde (33)" for offer in OFFERS)
        assert response.context["total"] == expected

    def test_filters_by_employer(self, db, client: Client):
        employer = next(
            s for s in STRUCTURES_BY_ID.values() if s["name"] == OFFERS[3]["employer"]
        )

        response = client.get(reverse("pages:offers"), {"employeur": employer["id"]})

        assert {o["employer"] for o in response.context["offers"]} == {employer["name"]}

    def test_htmx_request_renders_the_results_only(self, db, client: Client):
        response = client.get(reverse("pages:offers"), headers={"HX-Request": "true"})

        assert [t.name for t in response.templates][0] == (
            "pages/components/_offers_results.html"
        )

    def test_history_restore_renders_the_whole_page(self, db, client: Client):
        response = client.get(
            reverse("pages:offers"),
            headers={"HX-Request": "true", "HX-History-Restore-Request": "true"},
        )

        assert [t.name for t in response.templates][0] == "pages/offers.html"


class TestOffersJsonView:
    def test_returns_the_filtered_page_of_offers(self, db, client: Client):
        domain = "Médical et paramédical"

        response = client.get(reverse("pages:offers_json"), {"domaine": domain})

        data = response.json()
        assert data["total"] == sum(offer["domain"] == domain for offer in OFFERS)
        assert data["search"]["domain"] == domain
        assert all(offer["domain"] == domain for offer in data["offers"])
        assert response.cookies["csrftoken"]


class TestEmployerSuggestionsView:
    def test_suggests_employers_matching_the_text(self, db, client: Client):
        response = client.get(
            reverse("pages:employer_suggestions"), {"q": "prefecture gironde"}
        )

        assert [e["name"] for e in response.json()["employers"]] == [
            "Préfecture de la Gironde"
        ]


class TestStructureTreeView:
    def test_lists_the_types_of_each_versant(self, db, client: Client):
        response = client.get(reverse("pages:structure_tree"))

        versants = response.json()["versants"]
        assert {versant["name"] for versant in versants} == {
            "Fonction publique de l'État",
            "Fonction publique Hospitalière",
            "Fonction publique Territoriale",
        }
        assert all(versant["types"] for versant in versants)


class TestStructureLeavesView:
    def test_lists_the_structures_of_a_type(self, db, client: Client):
        response = client.get(
            reverse("pages:structure_leaves"),
            {"versant": "Fonction publique Territoriale", "type": "Régions"},
        )

        names = [e["name"] for e in response.json()["employers"]]
        assert names
        assert all(name.startswith("Région") for name in names)


class TestOfferDetailView:
    def test_renders_offer_drawer(self, db, client: Client):
        offer = OFFERS[0]

        response = client.get(reverse("pages:offer_detail", args=[offer["id"]]))

        assert response.status_code == HTTPStatus.OK
        assert response.context["offer"] == offer


class TestOfferFavoriteView:
    def test_toggles_favorite_in_session(self, db, client: Client):
        url = reverse("pages:offer_favorite", args=[OFFERS[0]["id"]])

        response = client.post(url)

        assert response.status_code == HTTPStatus.OK
        assert client.session["favorites"] == [OFFERS[0]["id"]]
        assert 'aria-pressed="true"' in response.content.decode()

    def test_answers_in_json_when_asked(self, db, client: Client):
        url = reverse("pages:offer_favorite", args=[OFFERS[0]["id"]])

        response = client.post(url, headers={"Accept": "application/json"})

        assert response.json() == {"favorite": True}


class TestOfferDetailJsonView:
    def test_returns_the_offer(self, db, client: Client):
        offer = OFFERS[0]

        response = client.get(reverse("pages:offer_detail_json", args=[offer["id"]]))

        assert response.json()["offer"]["title"] == offer["title"]
