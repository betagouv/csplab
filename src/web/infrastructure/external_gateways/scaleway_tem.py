from django.conf import settings
from scaleway import Client
from scaleway.tem.v1alpha1 import TemV1Alpha1API


def tem_api() -> TemV1Alpha1API:
    return TemV1Alpha1API(
        Client(
            access_key=settings.SCALEWAY_TEM_ACCESS_KEY,
            secret_key=settings.SCALEWAY_TEM_SECRET_KEY,
            default_project_id=settings.SCALEWAY_TEM_PROJECT_ID,
            default_region="fr-par",
        )
    )
