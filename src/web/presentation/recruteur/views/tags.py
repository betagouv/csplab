from uuid import UUID

from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import status
from rest_framework.generics import ListAPIView
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from application.recruteur.services.create_tag import create_tag
from application.recruteur.services.delete_tag import delete_tag
from application.recruteur.services.list_tags import list_tags
from application.recruteur.services.update_tag import update_tag
from presentation.api.authentication import AtsErrorsMixin, SessionApiMixin
from presentation.api.serializers import ApiErrorSerializer
from presentation.commons.conditional_get import ConditionalGetMixin
from presentation.recruteur.serializers import (
    CreateTagSerializer,
    TagDetailSerializer,
    TagListQuerySerializer,
    UpdateTagSerializer,
)


class TagBaseView(AtsErrorsMixin, SessionApiMixin, APIView):
    pass


@extend_schema_view(
    get=extend_schema(
        summary="Liste des étiquettes d'un organisme",
        tags=["recruteur"],
        parameters=[TagListQuerySerializer],
        responses={200: TagDetailSerializer(many=True)},
    ),
    post=extend_schema(
        summary="Créer une étiquette dans un organisme",
        tags=["recruteur"],
        request=CreateTagSerializer,
        responses={201: TagDetailSerializer, 409: ApiErrorSerializer},
    ),
)
class OrganismeTagsView(ConditionalGetMixin, TagBaseView, ListAPIView):
    serializer_class = TagDetailSerializer

    def get_queryset(self):
        query = TagListQuerySerializer(data=self.request.query_params)
        query.is_valid(raise_exception=True)
        return list_tags(
            organisme_id=self.kwargs["organisme_uuid"],
            utilisateur=self.request.user,
            category=query.validated_data.get("category"),
        )

    def post(self, request: Request, organisme_uuid: UUID) -> Response:
        serializer = CreateTagSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        tag = create_tag(
            organisme_id=organisme_uuid,
            utilisateur=request.user,
            name=serializer.validated_data["name"],
            category=serializer.validated_data["category"],
            color=serializer.validated_data["color"],
        )
        return Response(TagDetailSerializer(tag).data, status=status.HTTP_201_CREATED)


@extend_schema_view(
    put=extend_schema(
        summary="Modifier une étiquette d'un organisme",
        tags=["recruteur"],
        request=UpdateTagSerializer,
        responses={200: TagDetailSerializer, 409: ApiErrorSerializer},
    ),
    delete=extend_schema(
        summary="Supprimer une étiquette d'un organisme",
        tags=["recruteur"],
        responses={204: None},
    ),
)
class OrganismeTagDetailView(TagBaseView):
    def put(self, request: Request, organisme_uuid: UUID, tag_uuid: UUID) -> Response:
        serializer = UpdateTagSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        tag = update_tag(
            organisme_id=organisme_uuid,
            tag_id=tag_uuid,
            utilisateur=request.user,
            name=serializer.validated_data["name"],
            color=serializer.validated_data["color"],
        )
        return Response(TagDetailSerializer(tag).data)

    def delete(
        self, request: Request, organisme_uuid: UUID, tag_uuid: UUID
    ) -> Response:
        delete_tag(
            organisme_id=organisme_uuid, tag_id=tag_uuid, utilisateur=request.user
        )
        return Response(status=status.HTTP_204_NO_CONTENT)
