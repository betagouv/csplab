from unittest.mock import patch

import pytest
from django.urls import reverse
from django.utils import timezone
from faker import Faker
from referentiel.value_objects.verse import Verse
from rest_framework import status

from application.identite.context_services.permission_service import (
    PermissionService,
)
from domain.identite.value_objects.permission_action import PermissionAction
from domain.recruteur.value_objects.roles import AgentOrganismeRole
from infrastructure.django_apps.commons.models import AuditLogModel
from infrastructure.django_apps.recruteur.models.organisme import (
    OrganismeModel,
    OrganismeQuerySet,
)
from infrastructure.django_apps.users.models import UserModel
from infrastructure.factories.identite.organisme_django_factory import (
    OrganismeAgentDjangoFactory,
    OrganismeDjangoFactory,
)
from infrastructure.factories.identite.utilisateur_django_factory import (
    UtilisateurDjangoFactory,
)
from infrastructure.factories.recruteur.recrutement_django_factory import (
    RecrutementDjangoFactory,
)
from tests.utils.dates import datetime_to_drf_representation

fake = Faker("fr_FR")

ORGANISME_URL = reverse("recruteur:organismes")
VALID_SIRET = fake.siret().replace(" ", "")
NOMBRE_REQUETES_ATTENDU = 5  # session, user, count, organismes, superviseurs
INVALID_CHECKSUM_SIRET = VALID_SIRET[:-1] + str((int(VALID_SIRET[-1]) + 1) % 10)
PERMISSION_DENIED = {"code": "permission_denied", "message": "Accès refusé."}
SERVER_ERROR = {
    "code": "server_error",
    "message": "Une erreur inattendue est survenue.",
}


@pytest.fixture
def staff_client(api_client):
    api_client.force_login(UtilisateurDjangoFactory(is_staff=True))
    return api_client


def _body(**overrides):
    return {
        "nom": fake.company(),
        "siret": VALID_SIRET,
        "versant": Verse.FPE.value,
        "gestion_ats": True,
        **overrides,
    }


def _post(client, body):
    return client.post(ORGANISME_URL, body, format="json")


class TestListOrganismes:
    def test_anonymous_access_is_unauthorized(self, api_client):
        response = api_client.get(ORGANISME_URL)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_get_returns_organismes(self, staff_client):
        organisme = OrganismeDjangoFactory(gestion_ats=True)
        RecrutementDjangoFactory(organisme=organisme)
        superviseur = OrganismeAgentDjangoFactory(
            organisme=organisme, role=AgentOrganismeRole.SUPERVISEUR.value
        ).agent
        invite = OrganismeAgentDjangoFactory(
            organisme=organisme,
            role=AgentOrganismeRole.SUPERVISEUR.value,
            agent__utilisateur__first_name="",
            agent__utilisateur__last_name="",
        ).agent
        OrganismeAgentDjangoFactory(
            organisme=organisme,
            role=AgentOrganismeRole.SUPERVISEUR.value,
            date_revocation=timezone.now(),
        )
        OrganismeAgentDjangoFactory(
            organisme=organisme, role=AgentOrganismeRole.AGENT.value
        )

        response = staff_client.get(ORGANISME_URL)

        assert response.status_code == status.HTTP_200_OK
        organisme.refresh_from_db()
        matching = next(
            o for o in response.json()["results"] if o["uuid"] == str(organisme.id)
        )
        last_activity = max(
            organisme.updated_at,
            *organisme.agents_liaisons.values_list("updated_at", flat=True),
        )
        assert matching == {
            "uuid": str(organisme.id),
            "nom": organisme.nom,
            "versant": organisme.versant,
            "siret": organisme.siret,
            "superviseurs": [
                {
                    "uuid": str(invite.utilisateur_id),
                    "prenom": "",
                    "nom": "",
                    "email": invite.utilisateur.email,
                    "pending": True,
                },
                {
                    "uuid": str(superviseur.utilisateur_id),
                    "prenom": superviseur.utilisateur.first_name,
                    "nom": superviseur.utilisateur.last_name,
                    "email": superviseur.utilisateur.email,
                    "pending": False,
                },
            ],
            "gestion_ats": True,
            "date_creation": datetime_to_drf_representation(organisme.created_at),
            "date_derniere_activite": datetime_to_drf_representation(last_activity),
            "nombre_agents": 3,
            "nombre_offres_publiees": 1,
            "authorized_actions": [
                action.value
                for action in PermissionAction
                if action
                in {
                    *PermissionService().authorized_actions_organisme(
                        AgentOrganismeRole.SUPERVISEUR,
                        utilisateur=UserModel(is_staff=True),
                        organisme_id=organisme.id,
                        organisme_ids_responsable=frozenset(),
                    ),
                    PermissionAction.UPDATE_ORGANISME,
                }
            ],
        }

    def test_get_query_count_does_not_grow_with_organismes(
        self, staff_client, django_assert_num_queries
    ):
        OrganismeDjangoFactory()
        with django_assert_num_queries(NOMBRE_REQUETES_ATTENDU):
            response = staff_client.get(ORGANISME_URL)
        assert response.status_code == status.HTTP_200_OK

        for organisme in OrganismeDjangoFactory.create_batch(3):
            OrganismeAgentDjangoFactory.create_batch(5, organisme=organisme)
            RecrutementDjangoFactory.create_batch(5, organisme=organisme)

        with django_assert_num_queries(NOMBRE_REQUETES_ATTENDU):
            response = staff_client.get(ORGANISME_URL)
        assert response.status_code == status.HTTP_200_OK

    def test_get_paginates_with_taille(self, staff_client):
        total, taille = 3, 2
        OrganismeDjangoFactory.create_batch(total)

        response = staff_client.get(ORGANISME_URL, {"taille": taille})

        body = response.json()
        assert response.status_code == status.HTTP_200_OK
        assert body["count"] == total
        assert len(body["results"]) == taille
        assert body["next"] is not None

    @pytest.mark.parametrize("filtre", ["mairie", "  MAIRIE ", "mAiRiE", "mâirié"])
    def test_get_filter_by_name_ignores_case_and_accents(self, staff_client, filtre):
        cible = OrganismeDjangoFactory(nom="Mairie de Lyon")
        OrganismeDjangoFactory(nom="Préfecture du Rhône")

        response = staff_client.get(ORGANISME_URL, {"filter": filtre})

        assert [r["uuid"] for r in response.json()["results"]] == [str(cible.id)]

    @pytest.mark.parametrize("filtre", ["%%%", "_airie", "mai%"])
    def test_get_filter_by_name_escapes_like_wildcards(self, staff_client, filtre):
        OrganismeDjangoFactory(nom="Mairie de Lyon")

        response = staff_client.get(ORGANISME_URL, {"filter": filtre})

        assert response.json()["count"] == 0

    @pytest.mark.parametrize("filtre", ["12345678", "123 456 78", " 1234 "])
    def test_get_filter_by_siret_strips_spaces(self, staff_client, filtre):
        cible = OrganismeDjangoFactory(siret="12345678901234")
        OrganismeDjangoFactory(siret="99999999999999")

        response = staff_client.get(ORGANISME_URL, {"filter": filtre})

        assert [r["uuid"] for r in response.json()["results"]] == [str(cible.id)]

    def test_get_filter_with_digits_does_not_search_name(self, staff_client):
        OrganismeDjangoFactory(nom="Bureau 123", siret="99999999999999")

        response = staff_client.get(ORGANISME_URL, {"filter": "123"})

        assert response.json()["count"] == 0

    @pytest.mark.parametrize("filtre", ["", "ab", " a ", "12", "1 2", "a b"])
    def test_get_filter_under_three_chars_is_ignored(self, staff_client, filtre):
        total = 2
        OrganismeDjangoFactory.create_batch(total)

        response = staff_client.get(ORGANISME_URL, {"filter": filtre})

        assert response.json()["count"] == total

    def test_get_filter_over_max_length_is_rejected(self, staff_client):
        response = staff_client.get(ORGANISME_URL, {"filter": "a" * 101})

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.json()["code"] == "invalid"
        assert list(response.json()["fields"]) == ["filter"]

    def test_get_filter_at_max_length_is_accepted(self, staff_client):
        response = staff_client.get(ORGANISME_URL, {"filter": "a" * 100})

        assert response.status_code == status.HTTP_200_OK

    def test_get_filter_excludes_deleted_organismes(self, staff_client):
        OrganismeDjangoFactory(nom="Mairie de Lyon", supprime_le=timezone.now())

        response = staff_client.get(ORGANISME_URL, {"filter": "mairie"})

        assert response.json()["count"] == 0

    def test_get_refuses_non_staff(self, authenticated_client):
        response = authenticated_client.get(ORGANISME_URL)

        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert response.json() == PERMISSION_DENIED

    def test_get_returns_500_on_unexpected_error(self, staff_client):
        with patch.object(
            OrganismeQuerySet, "with_counts", side_effect=Exception("unexpected")
        ):
            response = staff_client.get(ORGANISME_URL)

        assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
        assert response.json() == SERVER_ERROR


class TestCreateOrganisme:
    def test_anonymous_access_is_unauthorized(self, api_client):
        response = _post(api_client, _body())

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_staff_creates_and_persists_the_organisme(self, staff_client):
        body = _body()

        response = _post(staff_client, body)

        assert response.status_code == status.HTTP_201_CREATED
        organisme = OrganismeModel.objects.get(siret=VALID_SIRET)
        assert response.json() == {
            "uuid": str(organisme.id),
            "nom": body["nom"],
            "versant": Verse.FPE.value,
            "siret": VALID_SIRET,
            "superviseurs": "",
            "gestion_ats": True,
            "date_derniere_activite": datetime_to_drf_representation(
                organisme.date_derniere_activite
            ),
            "date_creation": datetime_to_drf_representation(organisme.date_creation),
        }

    def test_refuses_non_staff(self, authenticated_client):
        response = _post(authenticated_client, _body())

        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert response.json() == PERMISSION_DENIED
        assert not OrganismeModel.objects.exists()
        assert not AuditLogModel.objects.exists()

    def test_refuses_existing_siret(self, staff_client):
        OrganismeDjangoFactory(siret=VALID_SIRET)

        response = _post(staff_client, _body())

        assert response.status_code == status.HTTP_409_CONFLICT
        assert response.json() == {
            "code": "siret_already_exists",
            "message": "Un organisme avec ce SIRET existe déjà.",
        }
        assert OrganismeModel.objects.count() == 1
        assert not AuditLogModel.objects.exists()

    def test_refuses_siret_with_invalid_checksum(self, staff_client):
        response = _post(staff_client, _body(siret=INVALID_CHECKSUM_SIRET))

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        body = response.json()
        assert body["code"] == "invalid"
        assert body["fields"] == {"siret": ["SIRET invalide."]}
        assert not OrganismeModel.objects.exists()

    @pytest.mark.parametrize(
        ("overrides", "invalid_field"),
        [
            ({"nom": ""}, "nom"),
            ({"siret": "123"}, "siret"),
            ({"siret": "1" * 15}, "siret"),
            ({"versant": "UNKNOWN"}, "versant"),
            ({"gestion_ats": None}, "gestion_ats"),
        ],
    )
    def test_refuses_invalid_body(self, staff_client, overrides, invalid_field):
        response = _post(staff_client, _body(**overrides))

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.json()["code"] == "invalid"
        assert list(response.json()["fields"]) == [invalid_field]
        assert not OrganismeModel.objects.exists()

    @pytest.mark.parametrize(
        "missing_field", ["nom", "siret", "versant", "gestion_ats"]
    )
    def test_refuses_missing_field(self, staff_client, missing_field):
        body = _body()
        del body[missing_field]

        response = _post(staff_client, body)

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.json()["code"] == "invalid"
        assert list(response.json()["fields"]) == [missing_field]
