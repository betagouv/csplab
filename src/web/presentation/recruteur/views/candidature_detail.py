from uuid import UUID

from drf_spectacular.utils import extend_schema
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from application.recruteur.services.get_candidature import get_candidature
from presentation.api.authentication import AtsErrorsMixin, SessionApiMixin
from presentation.commons.conditional_get import ConditionalGetMixin
from presentation.recruteur.serializers import CandidatureDetailSerializer


@extend_schema(
    summary="Détail d'une candidature",
    tags=["recruteur"],
    responses={200: CandidatureDetailSerializer},
)
class CandidatureDetailView(
    ConditionalGetMixin, AtsErrorsMixin, SessionApiMixin, APIView
):
    def get(
        self,
        request: Request,
        organisme_uuid: UUID,
        recrutement_uuid: UUID,
        candidature_uuid: UUID,
    ) -> Response:
        result = get_candidature(
            organisme_id=organisme_uuid,
            recrutement_id=recrutement_uuid,
            candidature_id=candidature_uuid,
            utilisateur=request.user,
        )
        return Response(CandidatureDetailSerializer(result).data)
