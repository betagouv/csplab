from django.urls import path

from presentation.editorial.views import NewsDetailView, NewsListView

app_name = "editorial"

urlpatterns = [
    path("actualites", NewsListView.as_view(), name="news_list"),
    path("actualites/<slug:slug>", NewsDetailView.as_view(), name="news_detail"),
]
