from uuid import UUID

from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from application.recruteur.services.attach_organisme_agent import (
    attach_organisme_agent,
)
from application.recruteur.services.list_organisme_agents import list_organisme_agents
from application.recruteur.services.list_sole_responsable_recrutements import (
    list_sole_responsable_recrutements,
)
from application.recruteur.services.revoke_organisme_agent import (
    revoke_organisme_agent,
)
from application.recruteur.services.update_organisme_agent import (
    update_organisme_agent,
)
from domain.recruteur.value_objects.roles import AgentOffreRole, AgentOrganismeRole
from presentation.api.authentication import AtsErrorsMixin, SessionApiMixin
from presentation.api.serializers import ApiErrorSerializer
from presentation.commons.conditional_get import ConditionalGetMixin
from presentation.recruteur.serializers import (
    AgentOrganismeSerializer,
    SetAgentRoleOnOrganismeSerializer,
    SoleResponsableRecrutementSerializer,
    UpdateAgentOrganismeSerializer,
)


@extend_schema_view(
    get=extend_schema(
        summary="Liste des agents rattachés à un organisme",
        tags=["recruteur"],
        responses={200: AgentOrganismeSerializer(many=True)},
    ),
    post=extend_schema(
        summary="Rattacher un agent à un organisme",
        tags=["recruteur"],
        request=SetAgentRoleOnOrganismeSerializer,
        responses={
            201: AgentOrganismeSerializer,
            409: ApiErrorSerializer,
        },
    ),
    put=extend_schema(
        summary="Modifier ou revoquer un agent d'un organisme",
        tags=["recruteur"],
        request=UpdateAgentOrganismeSerializer,
        responses={
            200: AgentOrganismeSerializer,
            409: ApiErrorSerializer,
        },
    ),
)
class OrganismeAgentsView(
    ConditionalGetMixin, AtsErrorsMixin, SessionApiMixin, APIView
):
    def get(self, request: Request, organisme_uuid: UUID) -> Response:
        agents = list_organisme_agents(
            organisme_id=organisme_uuid, utilisateur=request.user
        )
        return Response(AgentOrganismeSerializer(agents, many=True).data)

    def post(self, request: Request, organisme_uuid: UUID) -> Response:
        serializer = SetAgentRoleOnOrganismeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data
        liaison = attach_organisme_agent(
            organisme_id=organisme_uuid,
            agent_id=data["agent_id"],
            role=AgentOrganismeRole(data["role"]),
            offre_role=AgentOffreRole(
                data.get("offre_role", AgentOffreRole.LECTEUR.value)
            ),
            utilisateur=request.user,
        )
        return Response(
            AgentOrganismeSerializer(liaison).data,
            status=status.HTTP_201_CREATED,
        )

    def put(self, request: Request, organisme_uuid: UUID) -> Response:
        serializer = UpdateAgentOrganismeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data
        if data.get("date_revocation"):
            liaison = revoke_organisme_agent(
                organisme_id=organisme_uuid,
                agent_id=data["agent_id"],
                utilisateur=request.user,
            )
        else:
            liaison = update_organisme_agent(
                organisme_id=organisme_uuid,
                agent_id=data["agent_id"],
                role=AgentOrganismeRole(data["role"]),
                offre_role=(
                    AgentOffreRole(data["offre_role"]) if "offre_role" in data else None
                ),
                utilisateur=request.user,
            )
        return Response(AgentOrganismeSerializer(liaison).data)


@extend_schema_view(
    get=extend_schema(
        summary="Recrutements actifs dont un agent est le seul responsable",
        tags=["recruteur"],
        responses={200: SoleResponsableRecrutementSerializer(many=True)},
    ),
)
class SoleResponsableRecrutementsView(
    ConditionalGetMixin, AtsErrorsMixin, SessionApiMixin, APIView
):
    def get(self, request: Request, organisme_uuid: UUID, agent_uuid: UUID) -> Response:
        recrutements = list_sole_responsable_recrutements(
            organisme_id=organisme_uuid,
            agent_id=agent_uuid,
            utilisateur=request.user,
        )
        return Response(
            SoleResponsableRecrutementSerializer(recrutements, many=True).data
        )
