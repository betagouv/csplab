from django.db.models import QuerySet
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework.generics import ListAPIView

from application.recruteur.services.list_organisme_logs import list_organisme_logs
from infrastructure.django_apps.commons.models import AuditLogModel
from presentation.api.authentication import AtsErrorsMixin, SessionApiMixin
from presentation.commons.conditional_get import ConditionalGetMixin
from presentation.commons.pagination import PageNumberLimitPagination
from presentation.recruteur.serializers import (
    AuditLogListQuerySerializer,
    AuditLogSerializer,
)


@extend_schema_view(
    get=extend_schema(
        summary="Journal d'activité d'un organisme, ses offres et ses recrutements",
        tags=["recruteur"],
        parameters=[AuditLogListQuerySerializer],
        responses={200: AuditLogSerializer(many=True)},
    ),
)
class OrganismeLogsView(
    ConditionalGetMixin, AtsErrorsMixin, SessionApiMixin, ListAPIView
):
    serializer_class = AuditLogSerializer
    pagination_class = PageNumberLimitPagination

    def get_queryset(self) -> QuerySet[AuditLogModel]:
        query = AuditLogListQuerySerializer(data=self.request.query_params)
        query.is_valid(raise_exception=True)
        return list_organisme_logs(
            organisme_id=self.kwargs["organisme_uuid"],
            utilisateur=self.request.user,
            event_types=query.validated_data["event_type"],
        )
