from uuid import UUID

from django.db.models import QuerySet
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import status
from rest_framework.generics import ListAPIView
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.request import Request
from rest_framework.response import Response

from application.recruteur.services.create_conversation import create_conversation
from application.recruteur.services.list_conversations import list_conversations
from infrastructure.django_apps.messagerie.models import ConversationModel
from presentation.api.authentication import AtsErrorsMixin, SessionApiMixin
from presentation.commons.conditional_get import NoStoreMixin
from presentation.commons.pagination import PageNumberLimitPagination
from presentation.recruteur.serializers import (
    ConversationSerializer,
    CreateConversationSerializer,
)


class ConversationPagination(PageNumberLimitPagination):
    page_size = 20


@extend_schema_view(
    get=extend_schema(
        summary="Liste des conversations d'une candidature",
        tags=["recruteur"],
        responses={
            200: ConversationSerializer(many=True),
        },
    ),
    post=extend_schema(
        summary="Créer une conversation sur une candidature",
        tags=["recruteur"],
        request={"multipart/form-data": CreateConversationSerializer},
        responses={
            201: ConversationSerializer,
        },
    ),
)
class CandidatureConversationsView(
    NoStoreMixin, AtsErrorsMixin, SessionApiMixin, ListAPIView
):
    serializer_class = ConversationSerializer
    pagination_class = ConversationPagination
    parser_classes = [MultiPartParser, FormParser]

    def get_queryset(self) -> QuerySet[ConversationModel]:
        return list_conversations(
            organisme_id=self.kwargs["organisme_uuid"],
            recrutement_id=self.kwargs["recrutement_uuid"],
            candidature_id=self.kwargs["candidature_uuid"],
            utilisateur=self.request.user,
        )

    def post(
        self,
        request: Request,
        organisme_uuid: UUID,
        recrutement_uuid: UUID,
        candidature_uuid: UUID,
    ) -> Response:
        serializer = CreateConversationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        conversation = create_conversation(
            organisme_id=organisme_uuid,
            recrutement_id=recrutement_uuid,
            candidature_id=candidature_uuid,
            objet=serializer.validated_data["objet"],
            content=serializer.validated_data["content"],
            documents=serializer.validated_data["documents"],
            utilisateur=request.user,
        )
        return Response(
            ConversationSerializer(conversation).data,
            status=status.HTTP_201_CREATED,
        )
