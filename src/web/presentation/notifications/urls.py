from django.urls import path

from presentation.notifications.views import tem_webhook

app_name = "notifications"

urlpatterns = [
    path("scaleway/tem/", tem_webhook, name="tem_webhook"),
]
