import logging

from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.parsers import JSONParser
from rest_framework.response import Response
from rest_framework.views import APIView

from application.ingestion.services.upsert_talentsoft_organismes import (
    upsert_talentsoft_organismes,
)
from config.logger_names import LoggerName
from presentation.api.authentication import PublicApiKeyOnlyMixin
from presentation.ingestion.serializers import (
    TalentsoftOrganismeUpsertInputSerializer,
    UpsertTalentsoftOrganismesRequestSerializer,
)

logger = logging.getLogger(LoggerName.INGESTION.value)


@extend_schema(exclude=True)
class TalentsoftOrganismesUpsertView(PublicApiKeyOnlyMixin, APIView):
    parser_classes = [JSONParser]
    serializer_class = UpsertTalentsoftOrganismesRequestSerializer

    def post(self, request):
        serializer = UpsertTalentsoftOrganismesRequestSerializer(data=request.data)
        if not serializer.is_valid():
            logger.warning(
                "TalentsoftOrganismesUpsertView: validation errors %s",
                serializer.errors,
            )
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        valid_items = []
        errors = []

        for item_data in request.data["talentsoft_organismes"]:
            item_serializer = TalentsoftOrganismeUpsertInputSerializer(data=item_data)
            if not item_serializer.is_valid():
                errors.append(
                    {
                        "talentsoft_organisme": {
                            "entity_code": item_data.get("entity_code"),
                            "organisme_id": item_data.get("organisme_id"),
                        },
                        "error": item_serializer.errors,
                    }
                )
                continue
            valid_items.append(item_serializer.validated_data)

        try:
            result = upsert_talentsoft_organismes(valid_items)
            result["errors"].extend(errors)
            return Response(result, status=status.HTTP_201_CREATED)
        except Exception as e:
            logger.error("TalentsoftOrganismesUpsertView: unexpected error %s", str(e))
            return Response(
                {"error": "Unexpected error"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
