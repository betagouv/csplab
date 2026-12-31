from django.urls import path
from django.views.generic import RedirectView

from presentation.editorial.views import (
    NewsDetailView,
    NewsImageView,
    NewsListView,
)

app_name = "editorial"

urlpatterns = [
    path("actualites", NewsListView.as_view(), name="news_list"),
    path(
        "actualites/",
        RedirectView.as_view(pattern_name="editorial:news_list", permanent=True),
    ),
    path(
        "actualites/images/<uuid:news_id>/<str:name>",
        NewsImageView.as_view(),
        name="news_image",
    ),
    path("actualites/<slug:slug>", NewsDetailView.as_view(), name="news_detail"),
]
