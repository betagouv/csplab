from drf_spectacular.utils import (
    extend_schema,
)
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from application.ingestion.services.list_sources import list_sources
from presentation.api.authentication import PublicApiKeyOnlyMixin
from presentation.ingestion.serializers import (
    SourceSerializer,
)


@extend_schema(exclude=True)
class SourcesListView(PublicApiKeyOnlyMixin, APIView):
    def get(self, request):
        try:
            return Response(SourceSerializer(list_sources(), many=True).data)
        except Exception:
            return Response(
                {"error": "Unexpected error"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
