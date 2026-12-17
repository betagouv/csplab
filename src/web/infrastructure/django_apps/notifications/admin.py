from django.contrib import admin

from infrastructure.django_apps.notifications.models import SentEmailModel
from infrastructure.django_apps.utils.admin import ReadOnlyAdminMixin


@admin.register(SentEmailModel)
class SentEmailAdmin(ReadOnlyAdminMixin, admin.ModelAdmin):
    list_display = (
        "created_at",
        "recipient",
        "template_name",
        "status",
        "status_updated_at",
    )
    list_filter = ("status", "template_name", "created_at")
    search_fields = ("recipient", "scaleway_email_id")
    ordering = ("-created_at",)
