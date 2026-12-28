from django.urls import path

from presentation.fret.views import (
    HomeView,
    OffreDetailView,
    OffreListView,
    OrganismeExportView,
    OrganismeListView,
    SourceListView,
)

app_name = "fret"

urlpatterns = [
    path("", HomeView.as_view(), name="home"),
    path("offres", SourceListView.as_view(), name="sources"),
    path("organismes", OrganismeListView.as_view(), name="organismes"),
    path("organismes.xlsx", OrganismeExportView.as_view(), name="organismes_export"),
    path("source/<uuid:source_id>", OffreListView.as_view(), name="offres"),
    path(
        "source/<uuid:source_id>/offre/<uuid:offre_id>",
        OffreDetailView.as_view(),
        name="offre",
    ),
]
