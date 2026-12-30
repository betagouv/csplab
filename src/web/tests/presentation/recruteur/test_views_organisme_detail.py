from datetime import datetime, timezone
from unittest.mock import Mock, patch
from uuid import UUID, uuid4

import pytest
from django.urls import reverse
from faker import Faker
from rest_framework import status

from application.identite.context_services.permission_service import (
    PermissionService,
)
from domain.identite.value_objects.permission_action import PermissionAction
from domain.recruteur.entities.etape_recrutement import EtapeRecrutement
from domain.recruteur.value_objects.categorie_etapes_recrutement import (
    CategorieEtapeRecrutement,
)
from domain.recruteur.value_objects.roles import AgentOrganismeRole
from infrastructure.django_apps.commons.enums import ObjectType
from infrastructure.django_apps.commons.models import AuditLogModel
from infrastructure.django_apps.recruteur.enums.motif_refus import MotifRefus
from infrastructure.django_apps.recruteur.models.organisme import OrganismeModel
from infrastructure.django_apps.users.models import UserModel
from infrastructure.factories.identite.organisme_django_factory import (
    OrganismeDjangoFactory,
    create_organisme_with_agent,
)
from infrastructure.factories.identite.utilisateur_django_factory import (
    UtilisateurDjangoFactory,
)
from infrastructure.factories.recruteur.etapes_recrutement_factory import (
    EtapeRecrutementFactory,
)
from tests.utils.dates import datetime_to_drf_representation

fake = Faker("fr_FR")

NB_ETAPES_PAR_DEFAUT = 6
PERMISSION_DENIED = {"code": "permission_denied", "message": "Accès refusé."}
NOT_FOUND = {"code": "not_found", "message": "Ressource introuvable."}
INVALID_CONFIGURATION = {
    "code": "invalid_etapes_configuration",
    "message": "La configuration des étapes est invalide.",
}
NAME_ALREADY_USED = {
    "code": "etape_name_already_used",
    "message": "Une étape portant ce nom existe déjà dans le processus.",
}
SERVER_ERROR = {
    "code": "server_error",
    "message": "Une erreur inattendue est survenue.",
}

ORGANISME_UUID = fake.uuid4()
ORGANISME_URL = reverse(
    "recruteur:organisme_detail", kwargs={"organisme_uuid": ORGANISME_UUID}
)


def _authorized_actions(*, is_staff: bool) -> list[str]:
    permissions = PermissionService()
    utilisateur = UserModel(is_staff=is_staff)
    actions = {
        *permissions.authorized_actions_organisme(
            AgentOrganismeRole.SUPERVISEUR,
            utilisateur=utilisateur,
            organisme_id=UUID(ORGANISME_UUID),
            organisme_ids_responsable=frozenset(),
        ),
        *permissions.authorized_actions_staff_organisme(utilisateur),
    }
    return [action.value for action in PermissionAction if action in actions]


ETAPES_URL = reverse(
    "recruteur:organisme_parametres_etapes",
    kwargs={"organisme_uuid": ORGANISME_UUID},
)
INIT_ETAPES_URL = reverse(
    "recruteur:organisme_parametres_etapes_init",
    kwargs={"organisme_uuid": ORGANISME_UUID},
)
MOTIFS_REFUS_URL = reverse(
    "recruteur:organisme_parametres_motifs_refus",
    kwargs={"organisme_uuid": ORGANISME_UUID},
)

ACTIONS_PAR_CATEGORIE = {
    "ENTREE": ["rename_etape", "insert_etape_after"],
    "EN_COURS": [
        "rename_etape",
        "move_etape",
        "delete_etape",
        "insert_etape_before",
        "insert_etape_after",
    ],
    "REFUS": ["rename_etape", "insert_etape_before"],
    "ACCEPTE": ["rename_etape"],
}

VALID_ETAPES_PAYLOAD = [
    {"nom": "Réception", "categorie": "ENTREE"},
    {"nom": "Entretien", "categorie": "EN_COURS"},
    {"nom": "Refus", "categorie": "REFUS"},
    {"nom": "Recrutement", "categorie": "ACCEPTE"},
]


def etapes_as_json(etapes: tuple[EtapeRecrutement, ...]) -> list[dict]:
    return [
        {
            "uuid": str(etape.entity_id),
            "nom": etape.nom,
            "categorie": etape.categorie.name,
        }
        for etape in etapes
    ]


def _organisme_audit_logs():
    return list(
        AuditLogModel.objects.filter(
            object_type=ObjectType.ORGANISME, object_id=UUID(ORGANISME_UUID)
        )
    )


@pytest.fixture
def staff_client(api_client):
    staff_user = UtilisateurDjangoFactory(is_staff=True)
    api_client.force_login(staff_user)
    return api_client


class TestOrganismeDetailView:
    def test_anonymous_access_is_unauthorized(self, api_client):
        response = api_client.put(ORGANISME_URL, {}, format="json")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_anonymous_get_is_unauthorized(self, api_client):
        assert api_client.get(ORGANISME_URL).status_code == (
            status.HTTP_401_UNAUTHORIZED
        )

    def test_staff_gets_organisme(self, staff_client):
        organisme = OrganismeDjangoFactory(
            id=UUID(ORGANISME_UUID),
            gestion_ats=True,
            date_creation=datetime(2019, 3, 1, 9, 0, tzinfo=timezone.utc),
            date_derniere_activite=datetime(2026, 1, 15, 10, 0, tzinfo=timezone.utc),
        )

        response = staff_client.get(ORGANISME_URL)

        assert response.status_code == status.HTTP_200_OK
        assert response.json() == {
            "uuid": ORGANISME_UUID,
            "nom": organisme.nom,
            "versant": organisme.versant,
            "siret": organisme.siret,
            "gestion_ats": True,
            "date_creation": "2019-03-01T09:00:00Z",
            "date_derniere_activite": "2026-01-15T10:00:00Z",
            "authorized_actions": _authorized_actions(is_staff=True),
        }

    def test_superviseur_gets_organisme(self, authenticated_client, test_user):
        organisme = _superviseur(test_user)

        response = authenticated_client.get(ORGANISME_URL)

        assert response.status_code == status.HTTP_200_OK
        assert response.json()["uuid"] == ORGANISME_UUID
        assert response.json()["nom"] == organisme.nom
        assert response.json()["authorized_actions"] == _authorized_actions(
            is_staff=False
        )

    def test_authorized_actions_match_the_list_of_organismes(self, staff_client):
        OrganismeDjangoFactory(id=UUID(ORGANISME_UUID))

        detail = staff_client.get(ORGANISME_URL).json()
        liste = staff_client.get(reverse("recruteur:organismes")).json()

        assert [
            organisme["authorized_actions"]
            for organisme in liste["results"]
            if organisme["uuid"] == ORGANISME_UUID
        ] == [detail["authorized_actions"]]

    @pytest.mark.parametrize(
        "client_fixture",
        ["authenticated_client", "staff_client"],
        ids=["superviseur", "staff"],
    )
    def test_exposes_list_organisme_logs_to_superviseur_and_staff(
        self, request, test_user, client_fixture
    ):
        _superviseur(test_user)

        response = request.getfixturevalue(client_fixture).get(ORGANISME_URL)

        assert response.status_code == status.HTTP_200_OK
        assert "list_organisme_logs" in response.json()["authorized_actions"]

    def test_membre_is_hidden(self, authenticated_client, test_user):
        _membre_agent(test_user)

        response = authenticated_client.get(ORGANISME_URL)

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == NOT_FOUND

    def test_superviseur_of_another_organisme_is_hidden(
        self, authenticated_client, test_user
    ):
        _superviseur_of_another_organisme(test_user)

        response = authenticated_client.get(ORGANISME_URL)

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == NOT_FOUND

    def test_unknown_organisme_returns_404(self, staff_client):
        response = staff_client.get(ORGANISME_URL)

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == NOT_FOUND

    @pytest.mark.parametrize(
        "client_fixture",
        ["authenticated_client", "staff_client"],
        ids=["superviseur", "staff"],
    )
    def test_supprime_organisme_returns_404(self, request, test_user, client_fixture):
        _supprime_organisme(test_user)

        response = request.getfixturevalue(client_fixture).get(ORGANISME_URL)

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == NOT_FOUND

    def test_get_maps_unexpected_service_error_to_500(self, staff_client):
        OrganismeDjangoFactory(id=UUID(ORGANISME_UUID))

        with patch.object(
            PermissionService, "authorize", side_effect=Exception("unexpected")
        ):
            response = staff_client.get(ORGANISME_URL)

        assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
        assert response.json() == SERVER_ERROR

    def test_staff_updates_organisme(self, authenticated_client, test_user):
        organisme = _staff_without_liaison(test_user)
        ancienne_activite = datetime(2020, 1, 2, tzinfo=timezone.utc)
        OrganismeModel.objects.filter(pk=organisme.pk).update(
            gestion_ats=False,
            versant="FPE",
            date_creation=datetime(2019, 3, 1, tzinfo=timezone.utc),
            date_derniere_activite=ancienne_activite,
        )
        nouveau_nom = fake.name()
        body = {"nom": nouveau_nom, "gestion_ats": True, "versant": "FPT"}

        response = authenticated_client.put(ORGANISME_URL, body)

        assert response.status_code == status.HTTP_200_OK
        organisme.refresh_from_db()
        assert response.json() == {
            "uuid": ORGANISME_UUID,
            "nom": nouveau_nom,
            "versant": "FPT",
            "siret": organisme.siret,
            "gestion_ats": True,
            "date_creation": datetime_to_drf_representation(organisme.date_creation),
            "date_derniere_activite": datetime_to_drf_representation(
                organisme.date_derniere_activite
            ),
        }
        assert organisme.nom == nouveau_nom
        assert organisme.versant == "FPT"
        assert organisme.gestion_ats is True
        assert organisme.date_derniere_activite > ancienne_activite

    @pytest.mark.parametrize(
        ("changes", "changed_fields"),
        [
            ({"nom": "Commune de Paris"}, ["nom"]),
            ({"versant": "FPT"}, ["versant"]),
            ({"gestion_ats": True}, ["gestion_ats"]),
            (
                {"nom": "Commune de Paris", "versant": "FPT", "gestion_ats": True},
                ["nom", "versant", "gestion_ats"],
            ),
        ],
        ids=["nom", "versant", "gestion_ats", "all"],
    )
    def test_update_is_audited(
        self, authenticated_client, test_user, changes, changed_fields
    ):
        organisme = _staff_without_liaison(test_user)
        body = {**_unchanged_body(organisme), **changes}

        response = authenticated_client.put(ORGANISME_URL, body)

        assert response.status_code == status.HTTP_200_OK
        assert list(
            AuditLogModel.objects.values_list(
                "object_type", "object_id", "action", "actor_id", "details"
            )
        ) == [
            (
                "organisme",
                UUID(ORGANISME_UUID),
                "OrganismeModifie",
                test_user.username,
                {"changed_fields": changed_fields},
            )
        ]

    def test_update_ignores_a_gestion_ats_never_filled_in(
        self, authenticated_client, test_user
    ):
        organisme = _staff_without_liaison(test_user)
        OrganismeModel.objects.filter(pk=organisme.pk).update(gestion_ats=None)
        body = {
            **_unchanged_body(organisme),
            "nom": "Commune de Paris",
            "gestion_ats": False,
        }

        response = authenticated_client.put(ORGANISME_URL, body)

        assert response.status_code == status.HTTP_200_OK
        assert AuditLogModel.objects.get().details == {"changed_fields": ["nom"]}

    def test_update_without_change_writes_nothing(
        self, authenticated_client, test_user
    ):
        organisme = _staff_without_liaison(test_user)
        ancienne_activite = datetime(2020, 1, 2, tzinfo=timezone.utc)
        OrganismeModel.objects.filter(pk=organisme.pk).update(
            date_derniere_activite=ancienne_activite
        )

        response = authenticated_client.put(ORGANISME_URL, _unchanged_body(organisme))

        assert response.status_code == status.HTTP_200_OK
        assert response.json()["nom"] == organisme.nom
        persisted = OrganismeModel.objects.get(pk=organisme.pk)
        assert persisted.date_derniere_activite == ancienne_activite
        assert persisted.updated_at == organisme.updated_at
        assert not AuditLogModel.objects.exists()

    @pytest.mark.parametrize(
        ("body", "invalid_fields"),
        [
            ({}, {"nom", "versant", "gestion_ats"}),
            ({"nom": "Commune", "gestion_ats": True}, {"versant"}),
            (
                {"nom": "Commune", "gestion_ats": True, "versant": "inconnu"},
                {"versant"},
            ),
        ],
        ids=["vide", "sans_versant", "versant_inconnu"],
    )
    def test_invalid_body_returns_400(
        self, authenticated_client, test_user, body, invalid_fields
    ):
        organisme = _staff_without_liaison(test_user)

        response = authenticated_client.put(ORGANISME_URL, body, format="json")

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.json()["code"] == "invalid"
        assert set(response.json()["fields"]) == invalid_fields
        assert OrganismeModel.objects.get(pk=organisme.pk).nom == organisme.nom
        assert not AuditLogModel.objects.exists()

    def test_put_unknown_organisme_returns_404(self, staff_client):
        body = {"nom": fake.name(), "gestion_ats": True, "versant": "FPT"}

        response = staff_client.put(ORGANISME_URL, body)

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == NOT_FOUND
        assert not AuditLogModel.objects.exists()


class TestEtapesRecrutementOrganismeView:
    def test_anonymous_access_is_unauthorized(self, api_client):
        response = api_client.get(ETAPES_URL)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_superviseur_gets_etapes(self, authenticated_client, test_user):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR,
            utilisateur=test_user,
            id=UUID(ORGANISME_UUID),
        )
        organisme.etapes = [
            {
                "entity_id": "7f1d4c3a-1b2e-4c5d-8e9f-0a1b2c3d4e5f",
                "categorie": "entree",
                "nom": "Réception",
            },
            {
                "entity_id": "2a3b4c5d-6e7f-4a8b-9c0d-1e2f3a4b5c6d",
                "categorie": "accepte",
                "nom": "Recrutement",
            },
        ]
        organisme.save(update_fields=["etapes"])

        response = authenticated_client.get(ETAPES_URL)

        assert response.status_code == status.HTTP_200_OK
        assert response.json() == [
            {
                "uuid": "7f1d4c3a-1b2e-4c5d-8e9f-0a1b2c3d4e5f",
                "nom": "Réception",
                "categorie": "ENTREE",
                "etape_actions": ["rename_etape", "insert_etape_after"],
            },
            {
                "uuid": "2a3b4c5d-6e7f-4a8b-9c0d-1e2f3a4b5c6d",
                "nom": "Recrutement",
                "categorie": "ACCEPTE",
                "etape_actions": ["rename_etape"],
            },
        ]

    @pytest.mark.parametrize(
        "client_fixture",
        ["authenticated_client", "staff_client"],
        ids=["superviseur", "staff"],
    )
    def test_etapes_carry_their_actions(self, request, test_user, client_fixture):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR,
            utilisateur=test_user,
            id=UUID(ORGANISME_UUID),
        )
        organisme.initialize_default_etapes()
        organisme.save(update_fields=["etapes"])

        response = request.getfixturevalue(client_fixture).get(ETAPES_URL)

        assert response.status_code == status.HTTP_200_OK
        assert [
            (etape["categorie"], etape["etape_actions"]) for etape in response.json()
        ] == [
            ("ENTREE", ["rename_etape", "insert_etape_after"]),
            ("EN_COURS", ACTIONS_PAR_CATEGORIE["EN_COURS"]),
            ("EN_COURS", ACTIONS_PAR_CATEGORIE["EN_COURS"]),
            ("EN_COURS", ACTIONS_PAR_CATEGORIE["EN_COURS"]),
            ("REFUS", ["rename_etape", "insert_etape_before"]),
            ("ACCEPTE", ["rename_etape"]),
        ]

    def test_the_only_en_cours_etape_cannot_be_deleted(
        self, authenticated_client, test_user
    ):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR,
            utilisateur=test_user,
            id=UUID(ORGANISME_UUID),
        )
        organisme.etapes = [
            {"entity_id": str(uuid4()), "categorie": categorie, "nom": categorie}
            for categorie in ("entree", "en_cours", "refus", "accepte")
        ]
        organisme.save(update_fields=["etapes"])

        response = authenticated_client.get(ETAPES_URL)

        assert response.json()[1]["etape_actions"] == [
            "rename_etape",
            "move_etape",
            "insert_etape_before",
            "insert_etape_after",
        ]

    def test_membre_gets_404(self, authenticated_client, test_user):
        create_organisme_with_agent(
            role=AgentOrganismeRole.AGENT,
            utilisateur=test_user,
            id=UUID(ORGANISME_UUID),
        )

        response = authenticated_client.get(ETAPES_URL)

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == NOT_FOUND

    def test_superviseur_of_another_organisme_gets_404(
        self, authenticated_client, test_user
    ):
        OrganismeDjangoFactory(id=UUID(ORGANISME_UUID))
        create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR, utilisateur=test_user
        )

        response = authenticated_client.get(ETAPES_URL)

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == NOT_FOUND

    def test_unknown_organisme_returns_404(self, staff_client):
        response = staff_client.get(ETAPES_URL)

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == NOT_FOUND

    @pytest.mark.parametrize(
        "client_fixture",
        ["authenticated_client", "staff_client"],
        ids=["superviseur", "staff"],
    )
    def test_supprime_organisme_returns_404(self, request, test_user, client_fixture):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR,
            utilisateur=test_user,
            id=UUID(ORGANISME_UUID),
        )
        organisme.supprime_le = datetime.now(timezone.utc)
        organisme.save(update_fields=["supprime_le"])

        response = request.getfixturevalue(client_fixture).get(ETAPES_URL)

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == NOT_FOUND


class TestInitEtapesRecrutementOrganismeView:
    def test_anonymous_access_is_unauthorized(self, api_client):
        response = api_client.post(INIT_ETAPES_URL)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_superviseur_initializes_etapes(self, authenticated_client, test_user):
        create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR,
            utilisateur=test_user,
            id=UUID(ORGANISME_UUID),
        )
        assert OrganismeModel.objects.get(id=UUID(ORGANISME_UUID)).etapes is None

        response = authenticated_client.post(INIT_ETAPES_URL)

        assert response.status_code == status.HTTP_201_CREATED
        persisted = OrganismeModel.objects.get(id=UUID(ORGANISME_UUID)).etapes
        expected = [
            ("Réception des candidatures", "ENTREE"),
            ("Présélection", "EN_COURS"),
            ("Entretien", "EN_COURS"),
            ("Proposition", "EN_COURS"),
            ("Refus", "REFUS"),
            ("Recrutement", "ACCEPTE"),
        ]
        assert response.json() == [
            {
                "uuid": etape["entity_id"],
                "nom": nom,
                "categorie": categorie,
                "etape_actions": ACTIONS_PAR_CATEGORIE[categorie],
            }
            for etape, (nom, categorie) in zip(persisted, expected, strict=True)
        ]

    def test_staff_without_liaison_initializes_etapes(self, staff_client):
        OrganismeDjangoFactory(id=UUID(ORGANISME_UUID))

        response = staff_client.post(INIT_ETAPES_URL)

        assert response.status_code == status.HTTP_201_CREATED
        persisted = OrganismeModel.objects.get(id=UUID(ORGANISME_UUID)).etapes
        assert len(persisted) == NB_ETAPES_PAR_DEFAUT
        assert [etape["uuid"] for etape in response.json()] == [
            etape["entity_id"] for etape in persisted
        ]

    def test_superviseur_replaces_existing_etapes(
        self, authenticated_client, test_user
    ):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR,
            utilisateur=test_user,
            id=UUID(ORGANISME_UUID),
            etapes=EtapeRecrutementFactory.create_entity_batch(),
        )
        organisme.refresh_from_db()
        anciens_ids = {etape["entity_id"] for etape in organisme.etapes}

        response = authenticated_client.post(INIT_ETAPES_URL)

        assert response.status_code == status.HTTP_201_CREATED
        organisme.refresh_from_db()
        assert anciens_ids.isdisjoint(e["entity_id"] for e in organisme.etapes)

    def test_initialization_is_audited(self, authenticated_client, test_user):
        create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR,
            utilisateur=test_user,
            id=UUID(ORGANISME_UUID),
        )

        authenticated_client.post(INIT_ETAPES_URL)

        logs = _organisme_audit_logs()
        assert len(logs) == 1
        assert logs[0].action == "OrganismeEtapesInitialises"
        assert logs[0].actor_id == test_user.username
        assert logs[0].object_id == UUID(ORGANISME_UUID)

    def test_updated_at_advances(self, authenticated_client, test_user):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR,
            utilisateur=test_user,
            id=UUID(ORGANISME_UUID),
        )
        updated_at_avant = organisme.updated_at

        authenticated_client.post(INIT_ETAPES_URL)

        organisme.refresh_from_db()
        assert organisme.updated_at > updated_at_avant

    def test_membre_is_hidden(self, authenticated_client, test_user):
        create_organisme_with_agent(
            role=AgentOrganismeRole.AGENT,
            utilisateur=test_user,
            id=UUID(ORGANISME_UUID),
        )

        response = authenticated_client.post(INIT_ETAPES_URL)

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == NOT_FOUND
        assert OrganismeModel.objects.get(id=UUID(ORGANISME_UUID)).etapes is None
        assert _organisme_audit_logs() == []

    def test_superviseur_of_another_organisme_is_hidden(
        self, authenticated_client, test_user
    ):
        OrganismeDjangoFactory(id=UUID(ORGANISME_UUID))
        create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR,
            utilisateur=test_user,
        )

        response = authenticated_client.post(INIT_ETAPES_URL)

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == NOT_FOUND
        assert OrganismeModel.objects.get(id=UUID(ORGANISME_UUID)).etapes is None
        assert _organisme_audit_logs() == []

    def test_unknown_organisme_returns_404(self, staff_client):
        response = staff_client.post(INIT_ETAPES_URL)

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == NOT_FOUND
        assert _organisme_audit_logs() == []

    def test_supprime_organisme_returns_404(self, authenticated_client, test_user):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR,
            utilisateur=test_user,
            id=UUID(ORGANISME_UUID),
        )
        organisme.supprime_le = datetime.now(timezone.utc)
        organisme.save(update_fields=["supprime_le"])

        response = authenticated_client.post(INIT_ETAPES_URL)

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == NOT_FOUND
        assert OrganismeModel.objects.get(id=UUID(ORGANISME_UUID)).etapes is None
        assert _organisme_audit_logs() == []

    @patch.object(
        AuditLogModel,
        "save",
        new=Mock(side_effect=RuntimeError("audit log write failed")),
    )
    def test_audit_failure_returns_500(self, authenticated_client, test_user):
        create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR,
            utilisateur=test_user,
            id=UUID(ORGANISME_UUID),
        )

        response = authenticated_client.post(INIT_ETAPES_URL)

        assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
        assert response.json() == SERVER_ERROR


UUID_INCONNU = fake.uuid4()


def _etapes_initiales():
    return EtapeRecrutementFactory.create_entity_batch()


def _superviseur(test_user):
    _, organisme = create_organisme_with_agent(
        role=AgentOrganismeRole.SUPERVISEUR,
        utilisateur=test_user,
        id=UUID(ORGANISME_UUID),
        etapes=_etapes_initiales(),
    )
    return organisme


def _staff_without_liaison(test_user):
    test_user.is_staff = True
    test_user.save(update_fields=["is_staff"])
    return OrganismeDjangoFactory(id=UUID(ORGANISME_UUID), etapes=_etapes_initiales())


def _unchanged_body(organisme):
    return {
        "nom": organisme.nom,
        "versant": organisme.versant,
        "gestion_ats": organisme.gestion_ats,
    }


def _membre_agent(test_user):
    create_organisme_with_agent(
        role=AgentOrganismeRole.AGENT,
        utilisateur=test_user,
        id=UUID(ORGANISME_UUID),
        etapes=_etapes_initiales(),
    )


def _superviseur_of_another_organisme(test_user):
    OrganismeDjangoFactory(id=UUID(ORGANISME_UUID), etapes=_etapes_initiales())
    create_organisme_with_agent(
        role=AgentOrganismeRole.SUPERVISEUR, utilisateur=test_user
    )


def _unknown_organisme(test_user):
    test_user.is_staff = True
    test_user.save(update_fields=["is_staff"])


def _supprime_organisme(test_user):
    organisme = _superviseur(test_user)
    organisme.supprime_le = datetime.now(timezone.utc)
    organisme.save(update_fields=["supprime_le"])


def _modifications(etapes: list[dict]) -> list[dict]:
    reception, preselection, entretien, _, refus, recrutement = etapes
    return [
        {
            "uuid": reception["entity_id"],
            "nom": "Candidatures reçues",
            "categorie": "ENTREE",
        },
        {"nom": "Sourcing", "categorie": "EN_COURS"},
        {"uuid": entretien["entity_id"], "nom": "Entretien", "categorie": "EN_COURS"},
        {
            "uuid": preselection["entity_id"],
            "nom": "Présélection",
            "categorie": "EN_COURS",
        },
        {"uuid": refus["entity_id"], "nom": "Refus", "categorie": "REFUS"},
        {
            "uuid": recrutement["entity_id"],
            "nom": "Recrutement",
            "categorie": "ACCEPTE",
        },
    ]


def _sans_entree(etapes: list[dict]) -> list[dict]:
    return _modifications(etapes)[1:]


def _uuid_inconnu(etapes: list[dict]) -> list[dict]:
    return [
        {**_modifications(etapes)[0], "uuid": UUID_INCONNU},
        *_modifications(etapes)[1:],
    ]


def _categorie_changee(etapes: list[dict]) -> list[dict]:
    _, preselection, entretien, proposition, refus, recrutement = etapes
    return [
        {"uuid": proposition["entity_id"], "nom": "Proposition", "categorie": "ENTREE"},
        {
            "uuid": preselection["entity_id"],
            "nom": "Présélection",
            "categorie": "EN_COURS",
        },
        {"uuid": entretien["entity_id"], "nom": "Entretien", "categorie": "EN_COURS"},
        {"uuid": refus["entity_id"], "nom": "Refus", "categorie": "REFUS"},
        {
            "uuid": recrutement["entity_id"],
            "nom": "Recrutement",
            "categorie": "ACCEPTE",
        },
    ]


def _uuid_en_double(etapes: list[dict]) -> list[dict]:
    reception, preselection, _, _, refus, recrutement = etapes
    return [
        {"uuid": reception["entity_id"], "nom": "Réception", "categorie": "ENTREE"},
        {
            "uuid": preselection["entity_id"],
            "nom": "Présélection",
            "categorie": "EN_COURS",
        },
        {
            "uuid": preselection["entity_id"],
            "nom": "Entretien",
            "categorie": "EN_COURS",
        },
        {"uuid": refus["entity_id"], "nom": "Refus", "categorie": "REFUS"},
        {
            "uuid": recrutement["entity_id"],
            "nom": "Recrutement",
            "categorie": "ACCEPTE",
        },
    ]


def _etapes_persistees():
    return OrganismeModel.objects.get(id=UUID(ORGANISME_UUID)).etapes


class TestPutEtapesRecrutementOrganismeView:
    def test_anonymous_access_is_unauthorized(self, api_client):
        response = api_client.put(ETAPES_URL, [], format="json")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_invalid_body_returns_400(self, authenticated_client):
        response = authenticated_client.put(
            ETAPES_URL,
            [{"nom": "Entretien", "categorie": "INVALIDE"}],
            format="json",
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_missing_nom_returns_400(self, authenticated_client):
        response = authenticated_client.put(
            ETAPES_URL,
            [VALID_ETAPES_PAYLOAD[0], {"categorie": "EN_COURS"}],
            format="json",
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.json()["code"] == "invalid"
        assert list(response.json()["fields"]) == ["1.nom"]
        assert response.json()["message"].startswith("1.nom : ")

    @pytest.mark.parametrize(
        "arrange",
        [
            pytest.param(_superviseur, id="superviseur"),
            pytest.param(_staff_without_liaison, id="staff_without_liaison"),
        ],
    )
    def test_updates_etapes(self, authenticated_client, test_user, arrange):
        organisme = arrange(test_user)
        reception, preselection, entretien, proposition, refus, recrutement = (
            organisme.etapes
        )
        payload = _modifications(organisme.etapes)
        updated_at_avant = organisme.updated_at

        response = authenticated_client.put(ETAPES_URL, payload, format="json")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        organisme.refresh_from_db()
        assert data == [
            {
                "uuid": etape["entity_id"],
                "nom": etape["nom"],
                "categorie": CategorieEtapeRecrutement(etape["categorie"]).name,
                "etape_actions": ACTIONS_PAR_CATEGORIE[
                    CategorieEtapeRecrutement(etape["categorie"]).name
                ],
            }
            for etape in organisme.etapes
        ]
        assert [(e["nom"], e["categorie"]) for e in data] == [
            (e["nom"], e["categorie"]) for e in payload
        ]
        sourcing = data[1]["uuid"]
        assert [e["uuid"] for e in data] == [
            reception["entity_id"],
            sourcing,
            entretien["entity_id"],
            preselection["entity_id"],
            refus["entity_id"],
            recrutement["entity_id"],
        ]
        assert sourcing not in {
            proposition["entity_id"],
            *(e["uuid"] for e in payload if "uuid" in e),
        }
        assert organisme.updated_at > updated_at_avant

    def test_organisme_without_etapes_receives_new_etapes(
        self, authenticated_client, test_user
    ):
        create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR,
            utilisateur=test_user,
            id=UUID(ORGANISME_UUID),
        )
        assert _etapes_persistees() is None

        response = authenticated_client.put(
            ETAPES_URL, VALID_ETAPES_PAYLOAD, format="json"
        )

        assert response.status_code == status.HTTP_200_OK
        assert [(e["nom"], e["categorie"]) for e in response.json()] == [
            (e["nom"], e["categorie"]) for e in VALID_ETAPES_PAYLOAD
        ]
        assert [e["entity_id"] for e in _etapes_persistees()] == [
            e["uuid"] for e in response.json()
        ]

    def test_update_is_audited(self, authenticated_client, test_user):
        organisme = _superviseur(test_user)
        reception, preselection, _, proposition, *_ = organisme.etapes

        response = authenticated_client.put(
            ETAPES_URL, _modifications(organisme.etapes), format="json"
        )

        assert response.status_code == status.HTTP_200_OK
        sourcing = response.json()[1]["uuid"]
        entries = AuditLogModel.objects.values_list(
            "object_type",
            "object_id",
            "action",
            "actor_id",
            "details__id",
            "details__name",
            "details__old_name",
        )
        organisme_id = UUID(ORGANISME_UUID)
        expected = [
            (
                "organisme",
                organisme_id,
                action,
                test_user.username,
                etape_id,
                nom,
                old_name,
            )
            for action, etape_id, nom, old_name in [
                (
                    "EtapeRenommee",
                    reception["entity_id"],
                    "Candidatures reçues",
                    "Réception des candidatures",
                ),
                ("EtapeAjoutee", sourcing, "Sourcing", None),
                ("EtapeReordonnee", preselection["entity_id"], "Présélection", None),
                (
                    "EtapeSupprimee",
                    proposition["entity_id"],
                    proposition["nom"],
                    None,
                ),
            ]
        ]
        expected.append(
            (
                "organisme",
                organisme_id,
                "OrganismeEtapesMisesAJour",
                test_user.username,
                None,
                None,
                None,
            )
        )
        assert sorted(entries, key=str) == sorted(expected, key=str)

    @pytest.mark.parametrize(
        "arrange",
        [
            pytest.param(_membre_agent, id="membre_agent"),
            pytest.param(
                _superviseur_of_another_organisme,
                id="superviseur_of_another_organisme",
            ),
        ],
    )
    def test_is_hidden(self, authenticated_client, test_user, arrange):
        arrange(test_user)
        etapes_avant = _etapes_persistees()

        response = authenticated_client.put(
            ETAPES_URL, VALID_ETAPES_PAYLOAD, format="json"
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == NOT_FOUND
        assert _etapes_persistees() == etapes_avant
        assert not AuditLogModel.objects.exists()

    @pytest.mark.parametrize(
        "arrange",
        [
            pytest.param(_unknown_organisme, id="unknown_organisme"),
            pytest.param(_supprime_organisme, id="supprime_organisme"),
        ],
    )
    def test_returns_404(self, authenticated_client, test_user, arrange):
        arrange(test_user)

        response = authenticated_client.put(
            ETAPES_URL, VALID_ETAPES_PAYLOAD, format="json"
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == NOT_FOUND
        assert not AuditLogModel.objects.exists()

    @pytest.mark.parametrize(
        "payload_of",
        [
            pytest.param(_sans_entree, id="sequence_invalide"),
            pytest.param(_uuid_inconnu, id="uuid_inconnu"),
            pytest.param(_categorie_changee, id="categorie_changee"),
            pytest.param(_uuid_en_double, id="uuid_en_double"),
        ],
    )
    def test_returns_400(self, authenticated_client, test_user, payload_of):
        organisme = _superviseur(test_user)
        etapes_avant = _etapes_persistees()

        response = authenticated_client.put(
            ETAPES_URL, payload_of(organisme.etapes), format="json"
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.json() == INVALID_CONFIGURATION
        assert _etapes_persistees() == etapes_avant
        assert not AuditLogModel.objects.exists()

    def test_same_name_in_two_categories_returns_409(
        self, authenticated_client, test_user
    ):
        organisme = _superviseur(test_user)
        etapes_avant = _etapes_persistees()
        payload = _modifications(organisme.etapes)
        payload[-1] = {**payload[-1], "nom": "Refus"}

        response = authenticated_client.put(ETAPES_URL, payload, format="json")

        assert response.status_code == status.HTTP_409_CONFLICT
        assert response.json() == NAME_ALREADY_USED
        assert _etapes_persistees() == etapes_avant
        assert not AuditLogModel.objects.exists()

    @patch.object(
        AuditLogModel,
        "save",
        new=Mock(side_effect=RuntimeError("audit log write failed")),
    )
    def test_audit_failure_returns_500(self, authenticated_client, test_user):
        organisme = _superviseur(test_user)

        response = authenticated_client.put(
            ETAPES_URL, _modifications(organisme.etapes), format="json"
        )

        assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
        assert response.json() == SERVER_ERROR


class TestOrganismeDetailViewDbVerified:
    @pytest.mark.parametrize(
        ("arrange", "expected_status", "expected_body"),
        [
            (_superviseur, status.HTTP_403_FORBIDDEN, PERMISSION_DENIED),
            (_membre_agent, status.HTTP_404_NOT_FOUND, NOT_FOUND),
        ],
        ids=["superviseur", "membre"],
    )
    def test_put_non_staff_is_refused(
        self, authenticated_client, test_user, arrange, expected_status, expected_body
    ):
        arrange(test_user)
        nom_avant = OrganismeModel.objects.get(pk=UUID(ORGANISME_UUID)).nom
        body = {"nom": fake.name(), "gestion_ats": True, "versant": "FPT"}

        response = authenticated_client.put(ORGANISME_URL, body)

        assert response.status_code == expected_status
        assert response.json() == expected_body
        assert OrganismeModel.objects.get(pk=UUID(ORGANISME_UUID)).nom == nom_avant
        assert not AuditLogModel.objects.exists()

    @pytest.mark.parametrize(
        "client_fixture",
        ["authenticated_client", "staff_client"],
        ids=["non_staff", "staff"],
    )
    def test_put_supprime_organisme_returns_404(self, request, client_fixture):
        client = request.getfixturevalue(client_fixture)
        organisme = OrganismeDjangoFactory(
            id=UUID(ORGANISME_UUID), supprime_le=datetime.now(timezone.utc)
        )
        body = {"nom": fake.name(), "gestion_ats": True, "versant": "FPT"}

        response = client.put(ORGANISME_URL, body)

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == NOT_FOUND
        assert OrganismeModel.objects.get(id=UUID(ORGANISME_UUID)).nom == organisme.nom
        assert not AuditLogModel.objects.exists()


class TestEtapesRecrutementOrganismeViewDbVerified:
    def test_staff_without_liaison_gets_empty_list_when_etapes_is_null(
        self, staff_client
    ):
        OrganismeDjangoFactory(id=UUID(ORGANISME_UUID))
        assert OrganismeModel.objects.get(id=UUID(ORGANISME_UUID)).etapes is None

        response = staff_client.get(ETAPES_URL)

        assert response.status_code == status.HTTP_200_OK
        assert response.json() == []


class TestMotifsRefusOrganismeView:
    def test_anonymous_access_is_unauthorized(self, api_client):
        response = api_client.get(MOTIFS_REFUS_URL)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_authenticated_non_agent_is_hidden(self, authenticated_client):
        OrganismeDjangoFactory(id=UUID(ORGANISME_UUID))

        response = authenticated_client.get(MOTIFS_REFUS_URL)

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == NOT_FOUND

    def test_unknown_organisme_returns_404(self, staff_client):
        response = staff_client.get(MOTIFS_REFUS_URL)

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == NOT_FOUND

    def test_agent_gets_full_motifs_list(self, authenticated_client, test_user):
        create_organisme_with_agent(
            role=AgentOrganismeRole.AGENT,
            utilisateur=test_user,
            id=UUID(ORGANISME_UUID),
        )

        response = authenticated_client.get(MOTIFS_REFUS_URL)

        assert response.status_code == status.HTTP_200_OK
        assert response.json() == [
            {"value": motif.value, "label": motif.label} for motif in MotifRefus
        ]

    def test_staff_without_role_is_allowed(self, staff_client):
        OrganismeDjangoFactory(id=UUID(ORGANISME_UUID))

        response = staff_client.get(MOTIFS_REFUS_URL)

        assert response.status_code == status.HTTP_200_OK
