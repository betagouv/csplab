from django.conf import settings
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from application.commons.services.check_health import check_health
from presentation.api.authentication import HealthcheckTokenMixin


@extend_schema(exclude=True)
class HealthView(HealthcheckTokenMixin, APIView):
    log_api_request = False

    def get(self, request):
        report = check_health()
        return Response(
            {
                **{
                    name: "ok" if healthy else "error"
                    for name, healthy in report.results.items()
                },
                "details": report.details,
                "commit": settings.DEPLOYED_VERSION or None,
            },
            status=status.HTTP_200_OK
            if all(report.results.values())
            else status.HTTP_503_SERVICE_UNAVAILABLE,
        )
