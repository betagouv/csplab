from typing import Any

from django.conf import settings
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.urls import reverse
from django.utils.cache import patch_cache_control, patch_vary_headers
from django.views import View

from presentation.pages.offers_search import offers_json
from presentation.pages.views_offers_base import (
    OfferDetailBase,
    OfferFavoriteBase,
    OffersListBase,
)

DATA_MAX_AGE_SECONDS = 300
JSON_CONTENT_TYPE = "application/json"
FAVORITES_SCRIPT_ID = "offers-mixte-favorites"


class MixteVersionMixin:
    mode = "mixte"
    list_url_name = "pages:offers_mixte"
    detail_url_name = "pages:offer_mixte_detail"
    favorite_url_name = "pages:offer_mixte_favorite"
    list_label = "version mixte"


class OffersMixteView(MixteVersionMixin, OffersListBase):
    template_name = "pages/offers_mixte.html"

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)
        context["json_url"] = reverse("pages:offers_mixte_data")
        context["login_url"] = reverse("candidate:login")
        context["favorites_script_id"] = FAVORITES_SCRIPT_ID
        context["vite_dev"] = settings.DEBUG
        return context


class OffersMixteDataView(View):
    def get(self, request: HttpRequest) -> HttpResponse:
        response = HttpResponse(offers_json(), content_type=JSON_CONTENT_TYPE)
        patch_cache_control(response, public=True, max_age=DATA_MAX_AGE_SECONDS)
        return response


class OfferMixteDetailView(MixteVersionMixin, OfferDetailBase):
    pass


class OfferMixteFavoriteView(MixteVersionMixin, OfferFavoriteBase):
    def not_connected(self, request: HttpRequest) -> HttpResponse:
        if _wants_json(request):
            return JsonResponse({"login_url": reverse("candidate:login")}, status=401)
        return super().not_connected(request)

    def respond(
        self, request: HttpRequest, offer: dict[str, Any], favorites: list[int]
    ) -> HttpResponse:
        if _wants_json(request):
            response = JsonResponse({"pressed": offer["id"] in favorites})
            patch_vary_headers(response, ["Accept"])
            return response
        return self.redirect_back(request, offer)


def _wants_json(request: HttpRequest) -> bool:
    return JSON_CONTENT_TYPE in request.headers.get("Accept", "")
