from uuid import uuid4

from django.urls import reverse
from rest_framework import status

from infrastructure.factories.candidate.candidature_django_factory import (
    CandidatureDjangoFactory,
)
from infrastructure.factories.commons.audit_log_django_factory import (
    AuditLogDjangoFactory,
)
from infrastructure.factories.identite.organisme_django_factory import (
    OrganismeDjangoFactory,
)
from infrastructure.factories.recruteur.recrutement_django_factory import (
    RecrutementDjangoFactory,
)
from presentation.recruteur.serializers import AuditLogSerializer
from presentation.recruteur.views.candidature_logs import _EVENEMENTS

NOMBRE_LOGS_SEED = 1 + len(_EVENEMENTS)
TAILLE_PAGE_LIMITEE = 2


def _url(organisme_uuid, recrutement_uuid, candidature_uuid):
    return reverse(
        "recruteur:organisme_recrutement_candidature_logs",
        kwargs={
            "organisme_uuid": organisme_uuid,
            "recrutement_uuid": recrutement_uuid,
            "candidature_uuid": candidature_uuid,
        },
    )


class TestCandidatureLogsView:
    def test_anonymous_access_is_unauthorized(self, api_client):
        response = api_client.get(_url(uuid4(), uuid4(), uuid4()))

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_unknown_candidature_is_not_found_with_a_fixed_message(
        self, authenticated_client
    ):
        organisme = OrganismeDjangoFactory()
        recrutement = RecrutementDjangoFactory(organisme=organisme)

        response = authenticated_client.get(_url(organisme.id, recrutement.pk, uuid4()))

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == {"error": "Cette candidature n'est pas accessible."}

    def test_limit_param_caps_page_size(self, authenticated_client):
        organisme = OrganismeDjangoFactory()
        recrutement = RecrutementDjangoFactory(organisme=organisme)
        candidature = CandidatureDjangoFactory(etape__recrutement=recrutement)

        response = authenticated_client.get(
            _url(organisme.id, recrutement.pk, candidature.id),
            {"limit": TAILLE_PAGE_LIMITEE},
        )

        assert response.status_code == status.HTTP_200_OK
        body = response.json()
        assert body["count"] == NOMBRE_LOGS_SEED
        assert len(body["results"]) == TAILLE_PAGE_LIMITEE
        assert body["next"] is not None


def _serialize(**details):
    log = AuditLogDjangoFactory.build(details=details)
    log.utilisateur_prenom = "Marie"
    log.utilisateur_nom = "Martin"
    return AuditLogSerializer(log).data


def test_serializer_exposes_the_type_related_type_and_name_of_details():
    data = _serialize(
        type="tag", id=str(uuid4()), name="Urgent", related_type="note", related_id="x"
    )

    assert (data["type"], data["related_type"], data["name"]) == (
        "tag",
        "note",
        "Urgent",
    )


def test_serializer_returns_null_when_details_are_empty():
    data = _serialize()

    assert (data["type"], data["related_type"], data["name"]) == (None, None, None)
