from typing import Any

from django.http import HttpRequest, HttpResponse
from django.utils.cache import patch_vary_headers

from presentation.pages.views_offers_base import (
    OfferDetailBase,
    OfferFavoriteBase,
    OffersListBase,
)

LOGIN_REDIRECT_HEADER = "HX-Redirect"
HTMX_VARY_HEADER = "HX-Request"


class HtmxVersionMixin:
    mode = "htmx"
    list_url_name = "pages:offers_htmx"
    detail_url_name = "pages:offer_htmx_detail"
    favorite_url_name = "pages:offer_htmx_favorite"
    list_label = "version htmx"


class OffersHtmxView(HtmxVersionMixin, OffersListBase):
    template_name = "pages/offers_htmx.html"
    fragment_template_name = "pages/components/_offers_htmx_results.html"

    def get_template_names(self) -> list[str]:
        if self.is_fragment_request():
            return [self.fragment_template_name]
        return [self.template_name]

    def is_fragment_request(self) -> bool:
        htmx = self.request.htmx  # type: ignore[attr-defined]
        return bool(htmx) and not htmx.history_restore_request

    def render_to_response(
        self, context: dict[str, Any], **response_kwargs: Any
    ) -> HttpResponse:
        response = super().render_to_response(context, **response_kwargs)
        patch_vary_headers(response, [HTMX_VARY_HEADER])
        return response


class OfferHtmxDetailView(HtmxVersionMixin, OfferDetailBase):
    pass


class OfferHtmxFavoriteView(HtmxVersionMixin, OfferFavoriteBase):
    def not_connected(self, request: HttpRequest) -> HttpResponse:
        if request.htmx:  # type: ignore[attr-defined]
            response = HttpResponse(status=204)
            response[LOGIN_REDIRECT_HEADER] = super().not_connected(request)["Location"]
            return response
        return super().not_connected(request)

    def respond(
        self, request: HttpRequest, offer: dict[str, Any], favorites: list[int]
    ) -> HttpResponse:
        if request.htmx:  # type: ignore[attr-defined]
            return self.render_button(request, offer, favorites)
        return self.redirect_back(request, offer)
