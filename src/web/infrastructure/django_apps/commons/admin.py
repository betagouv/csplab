from typing import Any

from django.contrib import admin
from django.core.paginator import Paginator
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.urls import reverse

from infrastructure.django_apps.commons.enums import Metric
from infrastructure.django_apps.commons.models import (
    AuditLoginLogModel,
    AuditLogModel,
    StatSnapshotModel,
)
from infrastructure.django_apps.utils.admin import ReadOnlyAdminMixin


@admin.register(AuditLogModel)
class AuditLogAdmin(ReadOnlyAdminMixin, admin.ModelAdmin):
    list_display = (
        "occurred_at",
        "actor_id",
        "actor_type",
        "action",
        "object_type",
        "object_id",
    )
    list_filter = (
        "action",
        "actor_type",
        "object_type",
        "occurred_at",
    )
    search_fields = ("actor_id", "object_id")


def stat_snapshot_list_view(request: HttpRequest) -> HttpResponse:
    """Read-only listing for StatSnapshotModel.

    StatSnapshotModel has a composite primary key, which Django admin
    refuses to register directly (ImproperlyConfigured), so this view
    stands in for a ModelAdmin.
    """
    queryset = StatSnapshotModel.objects.all()
    selected_metric_name = request.GET.get("metric_name", "")
    if selected_metric_name:
        queryset = queryset.filter(metric_name=selected_metric_name)

    page = Paginator(queryset, 100).get_page(request.GET.get("page"))
    labels = dict(Metric.choices)
    rows = [
        (snapshot, labels.get(snapshot.metric_name, snapshot.metric_name))
        for snapshot in page
    ]

    context = {
        **admin.site.each_context(request),
        "title": "Stat Snapshots",
        "page_obj": page,
        "rows": rows,
        "metrics": Metric.choices,
        "selected_metric_name": selected_metric_name,
    }
    return render(request, "admin/commons/stat_snapshot_list.html", context)


def _register_stat_snapshot_admin_link() -> None:
    """Surface stat_snapshot_list_view on the /admin index, in the Commons block.

    StatSnapshotModel can't be admin.site.register()-ed (composite primary
    key), so there is no ModelAdmin to generate the usual index entry.
    """
    original_get_app_list = admin.site.get_app_list

    def get_app_list_with_stat_snapshots(
        request: HttpRequest, app_label: str | None = None
    ) -> list[dict[str, Any]]:
        app_list = original_get_app_list(request, app_label=app_label)
        for app in app_list:
            if app["app_label"] == "commons":
                app["models"].append(
                    {
                        "name": "Stat Snapshots",
                        "object_name": "StatSnapshot",
                        "perms": {"view": True},
                        "admin_url": reverse("admin_stat_snapshot_list"),
                        "add_url": None,
                        "view_only": True,
                    }
                )
        return app_list

    admin.site.get_app_list = get_app_list_with_stat_snapshots  # type: ignore[method-assign]


_register_stat_snapshot_admin_link()


@admin.register(AuditLoginLogModel)
class AuditLoginLogAdmin(ReadOnlyAdminMixin, admin.ModelAdmin):
    list_display = (
        "occurred_at",
        "canal",
        "resultat",
        "utilisateur_id",
        "ip_address",
    )
    list_filter = ("canal", "resultat", "occurred_at")
    search_fields = ("utilisateur_id", "ip_address")
