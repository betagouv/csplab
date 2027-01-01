from uuid import UUID

from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from application.recruteur.services.add_candidature_tag import add_candidature_tag
from application.recruteur.services.remove_candidature_tag import (
    remove_candidature_tag,
)
from presentation.api.authentication import AtsErrorsMixin, SessionApiMixin
from presentation.api.serializers import ApiErrorSerializer
from presentation.recruteur.serializers import AddTagSerializer


class CandidatureTagBaseView(AtsErrorsMixin, SessionApiMixin, APIView):
    pass


@extend_schema_view(
    post=extend_schema(
        summary="Poser une étiquette sur une candidature",
        tags=["recruteur"],
        request=AddTagSerializer,
        responses={201: None, 409: ApiErrorSerializer},
    ),
)
class CandidatureTagsView(CandidatureTagBaseView):
    def post(
        self,
        request: Request,
        organisme_uuid: UUID,
        recrutement_uuid: UUID,
        candidature_uuid: UUID,
    ) -> Response:
        serializer = AddTagSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        add_candidature_tag(
            organisme_id=organisme_uuid,
            recrutement_id=recrutement_uuid,
            candidature_id=candidature_uuid,
            tag_id=serializer.validated_data["tag_uuid"],
            utilisateur=request.user,
        )
        return Response(status=status.HTTP_201_CREATED)


@extend_schema_view(
    delete=extend_schema(
        summary="Retirer une étiquette d'une candidature",
        tags=["recruteur"],
        responses={204: None},
    ),
)
class CandidatureTagDetailView(CandidatureTagBaseView):
    def delete(
        self,
        request: Request,
        organisme_uuid: UUID,
        recrutement_uuid: UUID,
        candidature_uuid: UUID,
        tag_uuid: UUID,
    ) -> Response:
        remove_candidature_tag(
            organisme_id=organisme_uuid,
            recrutement_id=recrutement_uuid,
            candidature_id=candidature_uuid,
            tag_id=tag_uuid,
            utilisateur=request.user,
        )
        return Response(status=status.HTTP_204_NO_CONTENT)
