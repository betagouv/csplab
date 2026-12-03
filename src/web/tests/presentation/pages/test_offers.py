from http import HTTPStatus

from django.test import Client
from django.urls import reverse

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
