from uuid import UUID

from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from application.recruteur.services.add_recrutement_agent_tag import (
    add_recrutement_agent_tag,
)
from application.recruteur.services.remove_recrutement_agent_tag import (
    remove_recrutement_agent_tag,
)
from presentation.api.authentication import AtsErrorsMixin, SessionApiMixin
from presentation.api.serializers import ApiErrorSerializer
from presentation.recruteur.serializers import AddTagSerializer


class RecrutementAgentTagBaseView(AtsErrorsMixin, SessionApiMixin, APIView):
    pass


@extend_schema_view(
    post=extend_schema(
        summary="Poser une étiquette sur un membre de l'équipe de recrutement",
        tags=["recruteur"],
        request=AddTagSerializer,
        responses={201: None, 409: ApiErrorSerializer},
    ),
)
class RecrutementAgentTagsView(RecrutementAgentTagBaseView):
    def post(
        self,
        request: Request,
        organisme_uuid: UUID,
        recrutement_uuid: UUID,
        agent_uuid: UUID,
    ) -> Response:
        serializer = AddTagSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        add_recrutement_agent_tag(
            organisme_id=organisme_uuid,
            recrutement_id=recrutement_uuid,
            agent_id=agent_uuid,
            tag_id=serializer.validated_data["tag_uuid"],
            utilisateur=request.user,
        )
        return Response(status=status.HTTP_201_CREATED)


@extend_schema_view(
    delete=extend_schema(
        summary="Retirer l'étiquette d'un membre de l'équipe de recrutement",
        tags=["recruteur"],
        responses={204: None},
    ),
)
class RecrutementAgentTagDetailView(RecrutementAgentTagBaseView):
    def delete(
        self,
        request: Request,
        organisme_uuid: UUID,
        recrutement_uuid: UUID,
        agent_uuid: UUID,
        tag_uuid: UUID,
    ) -> Response:
        remove_recrutement_agent_tag(
            organisme_id=organisme_uuid,
            recrutement_id=recrutement_uuid,
            agent_id=agent_uuid,
            tag_id=tag_uuid,
            utilisateur=request.user,
        )
        return Response(status=status.HTTP_204_NO_CONTENT)
