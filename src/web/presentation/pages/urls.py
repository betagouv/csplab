"""URL configuration for pages."""

from django.urls import path

from presentation.pages.views import (
    AccessibilityView,
    ApiChangelogView,
    ApiGuideView,
    EmployerSuggestionsView,
    HomeView,
    LegalNoticesView,
    OfferComparisonView,
    OfferDetailView,
    OfferFavoriteView,
    OfferProfileView,
    OffersView,
    PrivacyView,
    StructureLeavesView,
    TermsView,
)

app_name = "pages"

urlpatterns = [
    path("", HomeView.as_view(), name="home"),
    path("offres", OffersView.as_view(), name="offers"),
    path(
        "offres/employeurs",
        EmployerSuggestionsView.as_view(),
        name="employer_suggestions",
    ),
    path("offres/structures", StructureLeavesView.as_view(), name="structure_leaves"),
    path("offres/profil", OfferProfileView.as_view(), name="offer_profile"),
    path(
        "offres/<int:offer_id>/comparaison",
        OfferComparisonView.as_view(),
        name="offer_comparison",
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
