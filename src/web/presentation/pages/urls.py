"""URL configuration for pages."""

from django.urls import path

from presentation.pages.views import (
    AccessibilityView,
    ApiChangelogView,
    ApiGuideView,
    HomeView,
    LegalNoticesView,
    OfferDetailView,
    OfferFavoriteView,
    OffersView,
    PrivacyView,
    TermsView,
)
from presentation.pages.views_offers_htmx import (
    OfferHtmxDetailView,
    OfferHtmxFavoriteView,
    OffersHtmxView,
)
from presentation.pages.views_offers_mixte import (
    OfferMixteDetailView,
    OfferMixteFavoriteView,
    OffersMixteDataView,
    OffersMixteView,
)

app_name = "pages"

urlpatterns = [
    path("", HomeView.as_view(), name="home"),
    path("offres", OffersView.as_view(), name="offers"),
    path("offres/htmx", OffersHtmxView.as_view(), name="offers_htmx"),
    path(
        "offres/htmx/<int:offer_id>",
        OfferHtmxDetailView.as_view(),
        name="offer_htmx_detail",
    ),
    path(
        "offres/htmx/<int:offer_id>/favori",
        OfferHtmxFavoriteView.as_view(),
        name="offer_htmx_favorite",
    ),
    path("offres/mixte", OffersMixteView.as_view(), name="offers_mixte"),
    path(
        "offres/mixte/donnees.json",
        OffersMixteDataView.as_view(),
        name="offers_mixte_data",
    ),
    path(
        "offres/mixte/<int:offer_id>",
        OfferMixteDetailView.as_view(),
        name="offer_mixte_detail",
    ),
    path(
        "offres/mixte/<int:offer_id>/favori",
        OfferMixteFavoriteView.as_view(),
        name="offer_mixte_favorite",
    ),
    path("offres/<int:offer_id>", OfferDetailView.as_view(), name="offer_detail"),
    path(
        "offres/<int:offer_id>/favori",
        OfferFavoriteView.as_view(),
        name="offer_favorite",
    ),
    path("conditions-generales", TermsView.as_view(), name="terms"),
    path("accessibilite", AccessibilityView.as_view(), name="accessibility"),
    path("confidentialite", PrivacyView.as_view(), name="privacy"),
    path("mentions-legales", LegalNoticesView.as_view(), name="legal_notices"),
    path("pages/guide_api", ApiGuideView.as_view(), name="api_guide"),
    path("pages/changelog_api", ApiChangelogView.as_view(), name="api_changelog"),
]
