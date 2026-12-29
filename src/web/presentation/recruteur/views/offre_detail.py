from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework.generics import RetrieveAPIView

from application.recruteur.services.get_offre import get_offre
from infrastructure.django_apps.referentiel.models.offer import OfferModel
from presentation.api.authentication import AtsErrorsMixin, SessionApiMixin
from presentation.commons.conditional_get import ConditionalGetMixin
from presentation.recruteur.serializers import OffreDetailSerializer


@extend_schema_view(
    get=extend_schema(
        summary="Détail d'une offre",
        tags=["recruteur"],
        responses={200: OffreDetailSerializer},
    ),
)
class OffreDetailView(
    ConditionalGetMixin, AtsErrorsMixin, SessionApiMixin, RetrieveAPIView
):
    serializer_class = OffreDetailSerializer

    def get_object(self) -> OfferModel:
        return get_offre(
            organisme_id=self.kwargs["organisme_uuid"],
            offre_id=self.kwargs["offre_uuid"],
            utilisateur=self.request.user,
        )
