from http import HTTPStatus
from uuid import UUID
from zoneinfo import ZoneInfo

from django.http import Http404, HttpRequest, HttpResponse
from django.urls import reverse
from django.utils import timezone
from django.utils.formats import date_format
from django.views.generic import DetailView, ListView, View

from application.editorial.errors.application_errors_editorial import (
    NewsImageNotFound,
    NewsNotFound,
)
from application.editorial.services.get_online_news import get_online_news
from application.editorial.services.list_online_news import list_online_news
from application.editorial.services.news_copy import read_copy
from application.editorial.services.news_images import (
    can_show_images,
    get_online_image,
)

PARIS = ZoneInfo("Europe/Paris")
LIST_TITLE = "Actualités"
LIST_DESCRIPTION = (
    "Les actualités de la fonction publique : événements, métiers et concours."
)
IMAGE_CONTENT_TYPES = {"jpg": "image/jpeg", "png": "image/png", "webp": "image/webp"}
# Private: a shared cache would still show the image once the news is withdrawn.
IMAGE_CACHE_CONTROL = "private, max-age=31536000, immutable"


class NewsListView(ListView):
    template_name = "editorial/news_list.html"
    paginate_by = 12

    def get_queryset(self):
        return list_online_news()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        page = context["page_obj"]
        title, description = LIST_TITLE, LIST_DESCRIPTION
        if page.number > 1:
            position = f"page {page.number} sur {page.paginator.num_pages}"
            title = f"{title} ({position})"
            description = f"{description} Liste, {position}."
        context.update(
            news_list=[news for row in page if (news := read_copy(row))],
            show_images=can_show_images(),
            page_numbers=page.paginator.get_elided_page_range(
                page.number, on_each_side=1, on_ends=2
            ),
            page_title=title,
            page_description=description,
            breadcrumb_data={"links": [], "current": LIST_TITLE},
        )
        return context


class NewsDetailView(DetailView):
    template_name = "editorial/news_detail.html"
    context_object_name = "news"

    def get_object(self, queryset=None):
        try:
            return get_online_news(self.kwargs["slug"])
        except NewsNotFound as error:
            raise Http404 from error

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        news = context["news"]
        published_at = timezone.localtime(news.published_at, PARIS)
        published_on = date_format(published_at, "j F Y")
        context.update(
            published_at=published_at.isoformat(),
            published_on=published_on,
            show_images=can_show_images(),
            page_description=news.summary
            or f"{news.title}, actualité publiée le {published_on}.",
            breadcrumb_data={
                "links": [{"title": LIST_TITLE, "url": reverse("editorial:news_list")}],
                "current": news.title,
            },
        )
        return context


class NewsImageView(View):
    def get(self, request: HttpRequest, news_id: UUID, name: str) -> HttpResponse:
        try:
            content = get_online_image(news_id, name)
        except NewsImageNotFound:
            return HttpResponse(
                status=HTTPStatus.NOT_FOUND, headers={"Cache-Control": "no-store"}
            )
        return HttpResponse(
            content,
            content_type=IMAGE_CONTENT_TYPES[name.rpartition(".")[2]],
            headers={"Cache-Control": IMAGE_CACHE_CONTROL},
        )
