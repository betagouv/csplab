from uuid import UUID

from drf_spectacular.utils import extend_schema
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from application.recruteur.services.update_motif_refus import update_motif_refus
from presentation.api.authentication import AtsErrorsMixin, SessionApiMixin
from presentation.api.serializers import ApiErrorSerializer
from presentation.recruteur.serializers import (
    MotifRefusSerializer,
    UpdateMotifRefusSerializer,
)


@extend_schema(
    summary="Modifier le motif de refus d'une candidature",
    tags=["recruteur"],
    request=UpdateMotifRefusSerializer,
    responses={200: MotifRefusSerializer, 409: ApiErrorSerializer},
)
class CandidatureMotifRefusView(AtsErrorsMixin, SessionApiMixin, APIView):
    def patch(
        self,
        request: Request,
        organisme_uuid: UUID,
        recrutement_uuid: UUID,
        candidature_uuid: UUID,
    ) -> Response:
        serializer = UpdateMotifRefusSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        candidature = update_motif_refus(
            organisme_id=organisme_uuid,
            recrutement_id=recrutement_uuid,
            candidature_id=candidature_uuid,
            motif_refus=serializer.validated_data["motif_refus"],
            utilisateur=request.user,
        )
        return Response(
            MotifRefusSerializer(
                {
                    "value": candidature.motif_refus,
                    "label": candidature.get_motif_refus_display(),
                }
            ).data
        )
