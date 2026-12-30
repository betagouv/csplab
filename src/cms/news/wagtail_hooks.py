from wagtail.snippets.models import register_snippet
from wagtail.snippets.views.snippets import SnippetViewSet

from news.models import News


class NewsViewSet(SnippetViewSet):
    model = News
    icon = "doc-full"
    add_to_admin_menu = True


register_snippet(NewsViewSet)
