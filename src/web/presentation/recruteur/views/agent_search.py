from uuid import UUID

from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from application.recruteur.services.search_agent_by_email import search_agent_by_email
from presentation.api.authentication import AtsErrorsMixin, SessionApiMixin
from presentation.commons.conditional_get import ConditionalGetMixin
from presentation.recruteur.serializers import (
    AgentRechercheSerializer,
    RechercheAgentQuerySerializer,
)


@extend_schema_view(
    get=extend_schema(
        summary="Rechercher un agent par email exact",
        tags=["recruteur"],
        parameters=[RechercheAgentQuerySerializer],
        responses={200: AgentRechercheSerializer(many=True)},
    ),
)
class AgentRechercheView(ConditionalGetMixin, AtsErrorsMixin, SessionApiMixin, APIView):
    def get(self, request: Request, organisme_uuid: UUID) -> Response:
        query = RechercheAgentQuerySerializer(data=request.query_params)
        query.is_valid(raise_exception=True)

        agents = search_agent_by_email(
            organisme_id=organisme_uuid,
            utilisateur=request.user,
            email=query.validated_data["email"],
        )
        return Response(AgentRechercheSerializer(agents, many=True).data)
