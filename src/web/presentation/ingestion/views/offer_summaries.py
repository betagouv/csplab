import logging

from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import exceptions, status
from rest_framework.generics import ListAPIView
from rest_framework.response import Response

from application.ingestion.interfaces.list_offers_input import GetFilteredOffersInput
from application.ingestion.services.list_offer_summaries import list_offer_summaries
from config.logger_names import LoggerName
from infrastructure.django_apps.referentiel.models.offer import (
    OfferModel,
    OfferQuerySet,
)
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


@extend_schema_view(
    get=extend_schema(
        summary="Liste des offres (format Talentsoft)",
        description="Simule l'API Talentsoft `offersummaries`.",
        tags=["fake-ts"],
        parameters=[OfferSummariesQuerySerializer],
        responses={
            200: FakeTsOfferSummarySerializer(many=True),
            400: GenericErrorSerializer,
            500: GenericErrorSerializer,
        },
    ),
)
class OfferSummariesView(PublicJwtOnlyMixin, ListAPIView):
    pagination_class = TalentsoftPagination
    serializer_class = FakeTsOfferSummarySerializer

    def get_queryset(self) -> OfferQuerySet:
        query = OfferSummariesQuerySerializer(data=self.request.query_params)
        query.is_valid(raise_exception=True)
        filters = {
            key: value
            for key, value in query.validated_data.items()
            if key not in PAGINATION_PARAMS
        }
        return list_offer_summaries(GetFilteredOffersInput(active=True, **filters))

    def paginate_queryset(self, queryset: OfferQuerySet) -> list[dict] | None:
        page: list[OfferModel] | None = super().paginate_queryset(queryset)
        if page is None:
            return None
        to_domain = OfferMapper().to_domain
        to_dict = OfferSummaryOutputMapper().to_dict
        return [to_dict(to_domain(offer)) for offer in page]

    def handle_exception(self, exc: Exception) -> Response:
        if isinstance(exc, exceptions.ValidationError):
            return Response(
                GenericErrorSerializer({"error": validation_message(exc)}).data,
                status=status.HTTP_400_BAD_REQUEST,
            )
        if isinstance(exc, exceptions.APIException):
            return super().handle_exception(exc)
        logger.error("Unexpected error in OfferSummariesView: %s", str(exc))
        return Response(
            GenericErrorSerializer({"error": "Unexpected error"}).data,
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
