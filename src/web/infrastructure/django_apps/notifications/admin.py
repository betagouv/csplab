from django.contrib import admin

from infrastructure.django_apps.notifications.models import (
    EmailBlocklistEntryModel,
    SentEmailModel,
)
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


@admin.register(EmailBlocklistEntryModel)
class EmailBlocklistEntryAdmin(admin.ModelAdmin):
    list_display = ("email", "reason", "ends_at", "created_at")
    list_filter = ("reason",)
    search_fields = ("email",)
    ordering = ("-created_at",)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
