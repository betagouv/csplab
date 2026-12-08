import logging

from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.exceptions import ValidationError as DRFValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from application.ingestion.interfaces.list_offers_input import GetFilteredOffersInput
from application.ingestion.services.list_offer_summaries import list_offer_summaries
from config.logger_names import LoggerName
from infrastructure.mappers.offer_mapper import OfferMapper
from presentation.api.authentication import PublicJwtOnlyMixin
from presentation.api.errors import validation_message
from presentation.api.serializers import GenericErrorSerializer
from presentation.commons.pagination import TalentsoftPagination
from presentation.ingestion.mappers import OfferSummaryOutputMapper
from presentation.ingestion.serializers import (
    FakeTsOfferSummarySerializer,
    OfferSummariesQuerySerializer,
)

logger = logging.getLogger(LoggerName.INGESTION.value)

PAGINATION_PARAMS = ("start", "count")


@extend_schema(
    summary="Liste des offres (format Talentsoft)",
    description="Simule l'API Talentsoft `offersummaries`.",
    tags=["fake-ts"],
    parameters=[OfferSummariesQuerySerializer],
    responses={
        200: FakeTsOfferSummarySerializer(many=True),
        400: GenericErrorSerializer,
        500: GenericErrorSerializer,
    },
)
class OfferSummariesView(PublicJwtOnlyMixin, APIView):
    pagination_class = TalentsoftPagination
    serializer_class = FakeTsOfferSummarySerializer

    def get(self, request):
        try:
            query = OfferSummariesQuerySerializer(data=request.query_params)
            query.is_valid(raise_exception=True)
            filters = {
                key: value
                for key, value in query.validated_data.items()
                if key not in PAGINATION_PARAMS
            }

            paginator = TalentsoftPagination()
            offers = paginator.paginate(
                list_offer_summaries(GetFilteredOffersInput(active=True, **filters)),
                request,
            )

            to_domain = OfferMapper().to_domain
            to_dict = OfferSummaryOutputMapper().to_dict
            return paginator.get_paginated_response(
                self.serializer_class(
                    [to_dict(to_domain(offer)) for offer in offers], many=True
                ).data
            )
        except DRFValidationError as e:
            serializer = GenericErrorSerializer({"error": validation_message(e)})
            return Response(
                serializer.data,
                status=status.HTTP_400_BAD_REQUEST,
            )
        except Exception as e:
            logger.error("Unexpected error in OfferSummariesView: %s", str(e))
            serializer = GenericErrorSerializer({"error": "Unexpected error"})
            return Response(
                serializer.data, status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
