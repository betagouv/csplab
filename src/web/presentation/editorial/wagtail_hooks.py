from django.urls import path, reverse
from wagtail import hooks
from wagtail.admin.menu import MenuItem

from presentation.editorial.template_views import (
    CreateFromTemplateView,
    PageTemplatesView,
)

EDITOR_HIDDEN_MENU_ITEMS = {"documents", "snippets", "reports", "help"}


@hooks.register("construct_main_menu")
def hide_menu_items_for_editors(request, menu_items):
    if request.user.is_superuser:
        return
    menu_items[:] = [
        item for item in menu_items if item.name not in EDITOR_HIDDEN_MENU_ITEMS
    ]


@hooks.register("construct_homepage_summary_items", order=1000)
def hide_documents_summary_for_editors(request, summary_items):
    if request.user.is_superuser:
        return
    summary_items[:] = [
        item for item in summary_items if "documents" not in item.template_name
    ]


@hooks.register("register_admin_urls")
def register_template_urls():
    return [
        path(
            "modeles/",
            PageTemplatesView.as_view(),
            name="editorial_templates",
        ),
        path(
            "modeles/<slug:template>/creer/",
            CreateFromTemplateView.as_view(),
            name="editorial_templates_create",
        ),
    ]


@hooks.register("register_admin_menu_item")
def register_template_menu_item():
    return MenuItem(
        "Modèles de page",
        reverse("editorial_templates"),
        icon_name="copy",
        order=150,
    )
