from typing import Any

from django.http import Http404, HttpRequest, HttpResponse, HttpResponseRedirect
from django.shortcuts import render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views import View
from django.views.generic import TemplateView

from presentation.pages.offers_search import (
    DETAIL_MISSIONS,
    DETAIL_PROFILE,
    favorites_of,
    find_offer,
    is_candidate_connected,
    list_context,
    toggle_favorite,
)

FAVORITE_TEMPLATE = "pages/components/_offer_favorite_form.html"


class OffersVersionMixin:
    mode: str
    list_url_name: str
    detail_url_name: str
    favorite_url_name: str
    list_label: str

    def version_context(self) -> dict[str, Any]:
        return {
            "mode": self.mode,
            "list_url_name": self.list_url_name,
            "detail_url_name": self.detail_url_name,
            "favorite_url_name": self.favorite_url_name,
        }


class OffersListBase(OffersVersionMixin, TemplateView):
    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)
        context.update(self.version_context())
        context.update(list_context(self.request.GET, self.request.session))
        context["next_url"] = self.request.get_full_path()
        context["list_label"] = self.list_label
        context["breadcrumb_data"] = {"links": [], "current": "Offres d'emploi"}
        return context


class OfferDetailBase(OffersVersionMixin, TemplateView):
    template_name = "pages/offer_detail_page.html"

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)
        offer = find_offer(kwargs["offer_id"])
        if offer is None:
            raise Http404
        context.update(self.version_context())
        context.update(
            offer=offer,
            favorites=favorites_of(self.request.session),
            next_url=self.request.get_full_path(),
            missions=DETAIL_MISSIONS,
            profile=DETAIL_PROFILE,
            list_label=self.list_label,
            breadcrumb_data={
                "links": [
                    {"url": reverse(self.list_url_name), "title": "Offres d'emploi"}
                ],
                "current": offer["title"],
            },
        )
        return context


class OfferFavoriteBase(OffersVersionMixin, View):
    def post(self, request: HttpRequest, offer_id: int) -> HttpResponse:
        offer = find_offer(offer_id)
        if offer is None:
            raise Http404
        if not is_candidate_connected(request.session):
            return self.not_connected(request)
        favorites = toggle_favorite(request.session, offer_id)
        return self.respond(request, offer, favorites)

    def not_connected(self, request: HttpRequest) -> HttpResponse:
        return HttpResponseRedirect(reverse("candidate:login"), status=303)

    def respond(
        self, request: HttpRequest, offer: dict[str, Any], favorites: list[int]
    ) -> HttpResponse:
        return self.redirect_back(request, offer)

    def redirect_back(
        self, request: HttpRequest, offer: dict[str, Any]
    ) -> HttpResponse:
        target = request.POST.get("next", "")
        if not url_has_allowed_host_and_scheme(
            target,
            allowed_hosts={request.get_host()},
            require_https=request.is_secure(),
        ):
            target = reverse(self.detail_url_name, args=[offer["id"]])
        return HttpResponseRedirect(target, status=303)

    def render_button(
        self, request: HttpRequest, offer: dict[str, Any], favorites: list[int]
    ) -> HttpResponse:
        return render(
            request,
            FAVORITE_TEMPLATE,
            {
                **self.version_context(),
                "offer": offer,
                "favorites": favorites,
                "next_url": request.POST.get("next", ""),
            },
        )
