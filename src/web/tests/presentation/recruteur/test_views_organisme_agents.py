from datetime import timedelta
from uuid import uuid4

import pytest
from django.urls import reverse
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from rest_framework import status

from domain.recruteur.value_objects.roles import (
    AgentOrganismeRole,
    AgentRecrutementRole,
)
from infrastructure.django_apps.commons.models import AuditLogModel
from infrastructure.django_apps.recruteur.models.organisme import OrganismeAgentModel
from infrastructure.django_apps.tag.models import RecrutementAgentTagModel
from infrastructure.django_apps.users.models import ProfilAgentModel
from infrastructure.factories.identite.agent_django_factory import (
    AgentDjangoFactory,
)
from infrastructure.factories.identite.organisme_django_factory import (
    OrganismeAgentDjangoFactory,
    OrganismeDjangoFactory,
    create_organisme_with_agent,
)
from infrastructure.factories.identite.utilisateur_django_factory import (
    UtilisateurDjangoFactory,
)
from infrastructure.factories.recruteur.recrutement_django_factory import (
    RecrutementAgentDjangoFactory,
)
from infrastructure.factories.tag.tag_django_factory import (
    RecrutementAgentTagDjangoFactory,
)

ORGANISME_UUID = str(uuid4())

AGENTS_URL = reverse(
    "recruteur:organisme_parametres_agents",
    kwargs={"organisme_uuid": ORGANISME_UUID},
)
SENT_DATE = "2001-01-01T00:00:00Z"
LIST_QUERY_COUNT = 6
NOT_FOUND = {"code": "not_found", "message": "Ressource introuvable."}
OWN_ROLE_NOT_MODIFIABLE = {
    "code": "own_role_not_modifiable",
    "message": (
        "Vous ne pouvez pas modifier votre propre rôle. "
        "Adressez-vous à un autre superviseur."
    ),
}
NEW_AGENT_EMAIL = "nouvel.agent@example.com"
RESPONSABLE = AgentRecrutementRole.RESPONSABLE.value


def _assert_invalid(response, field):
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.json()["code"] == "invalid"
    assert list(response.json()["fields"]) == [field]


def _url(organisme_id):
    return reverse(
        "recruteur:organisme_parametres_agents",
        kwargs={"organisme_uuid": str(organisme_id)},
    )


def _audit_logs():
    return list(
        AuditLogModel.objects.values_list(
            "object_type", "object_id", "action", "actor_id", "details"
        )
    )


def _vieillir_liaison(organisme_id, agent_id):
    OrganismeAgentModel.objects.filter(
        organisme_id=organisme_id, agent_id=agent_id
    ).update(updated_at=timezone.now() - timedelta(days=1))


def _liaisons():
    return sorted(
        OrganismeAgentModel.objects.values_list(
            "organisme_id", "agent_id", "role", "offre_role", "date_revocation"
        )
    )


def _sole_responsable_url(organisme_id, agent_id):
    return reverse(
        "recruteur:organisme_parametres_agent_sole_responsable_recrutements",
        kwargs={"organisme_uuid": str(organisme_id), "agent_uuid": str(agent_id)},
    )


def _organisme_with_agent(utilisateur):
    _, organisme = create_organisme_with_agent(
        role=AgentOrganismeRole.SUPERVISEUR,
        utilisateur=utilisateur,
    )
    agent = OrganismeAgentDjangoFactory(
        organisme=organisme,
        role=AgentOrganismeRole.AGENT.value,
    ).agent
    return organisme, agent


class TestOrganismeAgentsView:
    def test_anonymous_access_is_unauthorized(self, api_client):
        assert api_client.get(AGENTS_URL).status_code == status.HTTP_401_UNAUTHORIZED

    def test_list_agents_from_real_db(self, authenticated_client, test_user):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR,
            utilisateur=test_user,
            intitule_poste="Chargée de recrutement",
        )
        autre_agent = OrganismeAgentDjangoFactory(
            organisme=organisme,
            role=AgentOrganismeRole.AGENT.value,
            agent__intitule_poste="Recruteur",
        ).agent
        OrganismeAgentDjangoFactory(organisme=OrganismeDjangoFactory())

        response = authenticated_client.get(_url(organisme.id))

        assert response.status_code == status.HTTP_200_OK
        data = {entry["uuid"]: entry for entry in response.json()}
        assert data.keys() == {
            str(test_user.username),
            str(autre_agent.utilisateur_id),
        }
        assert data[str(test_user.username)] == {
            "uuid": str(test_user.username),
            "organisme_id": str(organisme.id),
            "nom": test_user.last_name,
            "prenom": test_user.first_name,
            "email": test_user.email,
            "pending": False,
            "poste": test_user.profil_agent.intitule_poste,
            "role": AgentOrganismeRole.SUPERVISEUR.value,
            "offre_role": "lecteur",
            "date_derniere_activite": test_user.last_login.isoformat().replace(
                "+00:00", "Z"
            ),
            "date_creation_compte": test_user.date_joined.isoformat().replace(
                "+00:00", "Z"
            ),
            "date_revocation": None,
        }
        assert (
            data[str(autre_agent.utilisateur_id)]["role"]
            == AgentOrganismeRole.AGENT.value
        )
        assert data[str(autre_agent.utilisateur_id)]["poste"] == "Recruteur"
        assert _audit_logs() == [
            (
                "organisme",
                organisme.id,
                "OrganismeAgentsConsultes",
                test_user.username,
                {},
            )
        ]

    def test_list_agents_excludes_revoked_agent(self, authenticated_client, test_user):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR,
            utilisateur=test_user,
        )
        autre_agent = OrganismeAgentDjangoFactory(
            organisme=organisme,
            role=AgentOrganismeRole.AGENT.value,
        ).agent
        OrganismeAgentModel.objects.filter(
            organisme_id=organisme.id, agent_id=autre_agent.utilisateur_id
        ).update(date_revocation=timezone.now())

        response = authenticated_client.get(_url(organisme.id))

        assert response.status_code == status.HTTP_200_OK
        data = {entry["uuid"]: entry for entry in response.json()}
        assert str(autre_agent.utilisateur_id) not in data

    def test_list_agents_query_count_does_not_grow_with_agents(
        self, authenticated_client, test_user, django_assert_num_queries
    ):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR,
            utilisateur=test_user,
        )
        OrganismeAgentDjangoFactory(organisme=organisme)

        with django_assert_num_queries(LIST_QUERY_COUNT):
            assert len(authenticated_client.get(_url(organisme.id)).json()) == 2  # noqa: PLR2004

        OrganismeAgentDjangoFactory(organisme=organisme)

        with django_assert_num_queries(LIST_QUERY_COUNT):
            assert len(authenticated_client.get(_url(organisme.id)).json()) == 3  # noqa: PLR2004

    def test_list_agents_hidden_from_agent(self, authenticated_client, test_user):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.AGENT,
            utilisateur=test_user,
        )

        response = authenticated_client.get(_url(organisme.id))

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == NOT_FOUND
        assert _audit_logs() == []

    def test_list_agents_hidden_from_non_member(self, authenticated_client):
        organisme = OrganismeDjangoFactory()

        response = authenticated_client.get(_url(organisme.id))

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == NOT_FOUND
        assert _audit_logs() == []

    def test_list_agents_unknown_organisme_returns_404(self, authenticated_client):
        response = authenticated_client.get(AGENTS_URL)

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == NOT_FOUND
        assert _audit_logs() == []

    def test_anonymous_post_is_unauthorized(self, api_client):
        response = api_client.post(AGENTS_URL, data={}, format="json")

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_attach_agent_persists_to_db(self, authenticated_client, test_user):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR,
            utilisateur=test_user,
        )
        bare_agent = AgentDjangoFactory()

        response = authenticated_client.post(
            _url(organisme.id),
            data={
                "email": bare_agent.utilisateur.email,
                "role": AgentOrganismeRole.AGENT.value,
            },
            format="json",
        )

        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["uuid"] == str(bare_agent.utilisateur_id)
        assert data["organisme_id"] == str(organisme.id)
        assert data["nom"] == bare_agent.utilisateur.last_name
        assert data["prenom"] == bare_agent.utilisateur.first_name
        assert data["email"] == bare_agent.utilisateur.email
        assert data["poste"] == bare_agent.intitule_poste
        assert data["role"] == AgentOrganismeRole.AGENT.value
        assert data["offre_role"] == "lecteur"
        assert OrganismeAgentModel.objects.filter(
            organisme_id=organisme.id,
            agent_id=bare_agent.utilisateur_id,
        ).exists()
        assert _audit_logs() == [
            (
                "organisme",
                organisme.id,
                "AgentOrganismeRoleAttache",
                test_user.username,
                {
                    "type": "agent",
                    "id": str(bare_agent.utilisateur_id),
                    "role": AgentOrganismeRole.AGENT.value,
                },
            )
        ]

    def test_attach_agent_reactivates_revoked_agent(
        self, authenticated_client, test_user
    ):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR,
            utilisateur=test_user,
        )
        revoked = OrganismeAgentDjangoFactory(
            organisme=organisme,
            role=AgentOrganismeRole.AGENT.value,
            date_revocation=timezone.now(),
        )
        _vieillir_liaison(organisme.id, revoked.agent_id)
        before = timezone.now()

        response = authenticated_client.post(
            _url(organisme.id),
            data={
                "email": revoked.agent.utilisateur.email,
                "role": AgentOrganismeRole.SUPERVISEUR.value,
            },
            format="json",
        )

        assert response.status_code == status.HTTP_201_CREATED
        assert response.json()["role"] == AgentOrganismeRole.SUPERVISEUR.value
        assert response.json()["date_revocation"] is None
        revoked.refresh_from_db()
        assert revoked.role == AgentOrganismeRole.SUPERVISEUR.value
        assert revoked.date_revocation is None
        assert revoked.updated_at >= before
        assert _audit_logs() == [
            (
                "organisme",
                organisme.id,
                "AgentOrganismeRoleAttache",
                test_user.username,
                {
                    "type": "agent",
                    "id": str(revoked.agent_id),
                    "role": AgentOrganismeRole.SUPERVISEUR.value,
                },
            )
        ]

    def test_attach_agent_by_staff(self, api_client):
        staff = UtilisateurDjangoFactory(is_staff=True)
        api_client.force_login(staff)
        organisme = OrganismeDjangoFactory()
        bare_agent = AgentDjangoFactory()

        response = api_client.post(
            _url(organisme.id),
            data={
                "email": bare_agent.utilisateur.email,
                "role": AgentOrganismeRole.SUPERVISEUR.value,
            },
            format="json",
        )

        assert response.status_code == status.HTTP_201_CREATED
        assert OrganismeAgentModel.objects.filter(
            organisme_id=organisme.id,
            agent_id=bare_agent.utilisateur_id,
            role=AgentOrganismeRole.SUPERVISEUR.value,
        ).exists()
        assert _audit_logs() == [
            (
                "organisme",
                organisme.id,
                "AgentOrganismeRoleAttache",
                staff.username,
                {
                    "type": "agent",
                    "id": str(bare_agent.utilisateur_id),
                    "role": AgentOrganismeRole.SUPERVISEUR.value,
                },
            )
        ]

    def test_attach_agent_hidden_from_membre(self, authenticated_client, test_user):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.AGENT,
            utilisateur=test_user,
        )
        bare_agent = AgentDjangoFactory()
        liaisons_before = _liaisons()

        response = authenticated_client.post(
            _url(organisme.id),
            data={
                "email": bare_agent.utilisateur.email,
                "role": AgentOrganismeRole.AGENT.value,
            },
            format="json",
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == NOT_FOUND
        assert _liaisons() == liaisons_before
        assert _audit_logs() == []

    def test_attach_agent_hidden_from_non_member(self, authenticated_client):
        organisme = OrganismeDjangoFactory()
        bare_agent = AgentDjangoFactory()
        liaisons_before = _liaisons()

        response = authenticated_client.post(
            _url(organisme.id),
            data={
                "email": bare_agent.utilisateur.email,
                "role": AgentOrganismeRole.AGENT.value,
            },
            format="json",
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == NOT_FOUND
        assert _liaisons() == liaisons_before
        assert _audit_logs() == []

    def test_attach_agent_already_attached_returns_conflict(
        self, authenticated_client, test_user
    ):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR,
            utilisateur=test_user,
        )
        autre_agent = OrganismeAgentDjangoFactory(
            organisme=organisme,
            role=AgentOrganismeRole.AGENT.value,
        ).agent
        liaisons_before = _liaisons()

        response = authenticated_client.post(
            _url(organisme.id),
            data={
                "email": autre_agent.utilisateur.email,
                "role": AgentOrganismeRole.SUPERVISEUR.value,
            },
            format="json",
        )

        assert response.status_code == status.HTTP_409_CONFLICT
        assert response.json() == {
            "code": "agent_already_attached",
            "message": "Cet agent est déjà rattaché à l'organisme.",
        }
        assert _liaisons() == liaisons_before
        assert _audit_logs() == []

    def test_attach_creates_the_account_of_an_unknown_person(
        self, authenticated_client, test_user
    ):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR,
            utilisateur=test_user,
        )

        response = authenticated_client.post(
            _url(organisme.id),
            data={"email": NEW_AGENT_EMAIL, "role": AgentOrganismeRole.AGENT.value},
            format="json",
        )

        assert response.status_code == status.HTTP_201_CREATED
        assert response.json()["email"] == NEW_AGENT_EMAIL
        assert response.json()["pending"] is True
        agent = ProfilAgentModel.objects.get(utilisateur__email=NEW_AGENT_EMAIL)
        assert response.json()["uuid"] == str(agent.utilisateur_id)
        assert _logged_actions() == [
            "AgentOrganismeRoleAttache",
            "ProfilAgentCree",
        ]

    def test_attach_agent_unknown_organisme_returns_404(self, authenticated_client):
        bare_agent = AgentDjangoFactory()

        response = authenticated_client.post(
            AGENTS_URL,
            data={
                "email": bare_agent.utilisateur.email,
                "role": AgentOrganismeRole.AGENT.value,
            },
            format="json",
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == NOT_FOUND
        assert _liaisons() == []
        assert _audit_logs() == []

    def test_set_agent_role_invalid_role(self, authenticated_client):
        response = authenticated_client.post(
            AGENTS_URL,
            data={"email": NEW_AGENT_EMAIL, "role": "not-a-role"},
            format="json",
        )

        _assert_invalid(response, "role")

    def test_set_agent_role_requires_email(self, authenticated_client):
        response = authenticated_client.post(
            AGENTS_URL,
            data={"role": AgentOrganismeRole.AGENT.value},
            format="json",
        )

        _assert_invalid(response, "email")

    def test_anonymous_put_is_unauthorized(self, api_client):
        response = api_client.put(AGENTS_URL, data={}, format="json")

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_update_agent(self, authenticated_client, test_user):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR,
            utilisateur=test_user,
        )
        autre_agent = OrganismeAgentDjangoFactory(
            organisme=organisme,
            role=AgentOrganismeRole.AGENT.value,
            agent__intitule_poste="Recruteur",
        ).agent
        _vieillir_liaison(organisme.id, autre_agent.utilisateur_id)
        before = timezone.now()

        response = authenticated_client.put(
            _url(organisme.id),
            data={
                "agent_id": str(autre_agent.utilisateur_id),
                "role": AgentOrganismeRole.SUPERVISEUR.value,
            },
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["uuid"] == str(autre_agent.utilisateur_id)
        assert data["role"] == AgentOrganismeRole.SUPERVISEUR.value
        assert data["date_revocation"] is None
        liaison = OrganismeAgentModel.objects.get(
            organisme_id=organisme.id, agent_id=autre_agent.utilisateur_id
        )
        assert liaison.role == AgentOrganismeRole.SUPERVISEUR.value
        assert liaison.date_revocation is None
        assert liaison.updated_at >= before
        assert _audit_logs() == [
            (
                "organisme",
                organisme.id,
                "AgentOrganismeRoleModifie",
                test_user.username,
                {
                    "type": "agent",
                    "id": str(autre_agent.utilisateur_id),
                    "role": AgentOrganismeRole.SUPERVISEUR.value,
                    "old_role": AgentOrganismeRole.AGENT.value,
                },
            )
        ]

    def test_update_agent_to_same_role_logs_no_old_role(
        self, authenticated_client, test_user
    ):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR,
            utilisateur=test_user,
        )
        autre_agent = OrganismeAgentDjangoFactory(
            organisme=organisme, role=AgentOrganismeRole.AGENT.value
        ).agent

        response = authenticated_client.put(
            _url(organisme.id),
            data={
                "agent_id": str(autre_agent.utilisateur_id),
                "role": AgentOrganismeRole.AGENT.value,
            },
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK
        assert [details for *_, details in _audit_logs()] == [
            {
                "type": "agent",
                "id": str(autre_agent.utilisateur_id),
                "role": AgentOrganismeRole.AGENT.value,
            }
        ]

    def test_update_revoked_agent_keeps_revocation(
        self, authenticated_client, test_user
    ):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR,
            utilisateur=test_user,
        )
        revoked_at = timezone.now()
        revoked = OrganismeAgentDjangoFactory(
            organisme=organisme,
            role=AgentOrganismeRole.AGENT.value,
            date_revocation=revoked_at,
        )

        response = authenticated_client.put(
            _url(organisme.id),
            data={
                "agent_id": str(revoked.agent_id),
                "role": AgentOrganismeRole.SUPERVISEUR.value,
            },
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.json()["date_revocation"] is not None
        revoked.refresh_from_db()
        assert revoked.role == AgentOrganismeRole.SUPERVISEUR.value
        assert revoked.date_revocation == revoked_at

    def test_update_agent_hidden_from_non_member(self, authenticated_client):
        organisme = OrganismeDjangoFactory()
        autre_agent = OrganismeAgentDjangoFactory(
            organisme=organisme,
            role=AgentOrganismeRole.AGENT.value,
        ).agent
        liaisons_before = _liaisons()

        response = authenticated_client.put(
            _url(organisme.id),
            data={
                "agent_id": str(autre_agent.utilisateur_id),
                "role": AgentOrganismeRole.SUPERVISEUR.value,
            },
            format="json",
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == NOT_FOUND
        assert _liaisons() == liaisons_before
        assert _audit_logs() == []

    def test_update_agent_hidden_from_membre(self, authenticated_client, test_user):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.AGENT,
            utilisateur=test_user,
        )
        autre_agent = OrganismeAgentDjangoFactory(
            organisme=organisme,
            role=AgentOrganismeRole.AGENT.value,
        ).agent
        liaisons_before = _liaisons()

        response = authenticated_client.put(
            _url(organisme.id),
            data={
                "agent_id": str(autre_agent.utilisateur_id),
                "role": AgentOrganismeRole.SUPERVISEUR.value,
            },
            format="json",
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == NOT_FOUND
        assert _liaisons() == liaisons_before
        assert _audit_logs() == []

    def test_update_agent_returns_404_when_not_attached(
        self, authenticated_client, test_user
    ):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR,
            utilisateur=test_user,
        )
        bare_agent = AgentDjangoFactory()
        liaisons_before = _liaisons()

        response = authenticated_client.put(
            _url(organisme.id),
            data={
                "agent_id": str(bare_agent.utilisateur_id),
                "role": AgentOrganismeRole.SUPERVISEUR.value,
            },
            format="json",
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == NOT_FOUND
        assert _liaisons() == liaisons_before
        assert _audit_logs() == []

    def test_update_agent_unknown_organisme_returns_404(self, authenticated_client):
        bare_agent = AgentDjangoFactory()

        response = authenticated_client.put(
            AGENTS_URL,
            data={
                "agent_id": str(bare_agent.utilisateur_id),
                "role": AgentOrganismeRole.SUPERVISEUR.value,
            },
            format="json",
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == NOT_FOUND
        assert _audit_logs() == []

    def test_update_agent_invalid_role(self, authenticated_client):
        response = authenticated_client.put(
            AGENTS_URL,
            data={"agent_id": str(uuid4()), "role": "not-a-role"},
            format="json",
        )

        _assert_invalid(response, "role")

    def test_update_agent_requires_agent_id(self, authenticated_client):
        response = authenticated_client.put(
            AGENTS_URL,
            data={"role": AgentOrganismeRole.AGENT.value},
            format="json",
        )

        _assert_invalid(response, "agent_id")

    def test_update_agent_requires_role(self, authenticated_client):
        response = authenticated_client.put(
            AGENTS_URL,
            data={"agent_id": str(uuid4())},
            format="json",
        )

        _assert_invalid(response, "role")

    def test_revoke_agent(self, authenticated_client, test_user):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR,
            utilisateur=test_user,
        )
        autre_agent = OrganismeAgentDjangoFactory(
            organisme=organisme,
            role=AgentOrganismeRole.AGENT.value,
        ).agent
        _vieillir_liaison(organisme.id, autre_agent.utilisateur_id)
        before = timezone.now()

        response = authenticated_client.put(
            _url(organisme.id),
            data={
                "agent_id": str(autre_agent.utilisateur_id),
                "role": AgentOrganismeRole.AGENT.value,
                "date_revocation": SENT_DATE,
            },
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.json()["date_revocation"] is not None
        liaison = OrganismeAgentModel.objects.get(
            organisme_id=organisme.id, agent_id=autre_agent.utilisateur_id
        )
        assert liaison.date_revocation >= before
        assert liaison.updated_at >= before
        assert _audit_logs() == [
            (
                "organisme",
                organisme.id,
                "AgentOrganismeRoleRevoque",
                test_user.username,
                {"type": "agent", "id": str(autre_agent.utilisateur_id)},
            )
        ]

    def test_revoke_already_revoked_agent_keeps_date_and_skips_audit(
        self, authenticated_client, test_user
    ):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR,
            utilisateur=test_user,
        )
        revoked_at = timezone.now()
        revoked = OrganismeAgentDjangoFactory(
            organisme=organisme,
            role=AgentOrganismeRole.AGENT.value,
            date_revocation=revoked_at,
        )
        membre = RecrutementAgentDjangoFactory(
            recrutement__organisme=organisme, agent=revoked.agent
        )
        RecrutementAgentTagDjangoFactory(recrutement_agent=membre)

        response = authenticated_client.put(
            _url(organisme.id),
            data={
                "agent_id": str(revoked.agent_id),
                "role": AgentOrganismeRole.AGENT.value,
                "date_revocation": SENT_DATE,
            },
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK
        assert parse_datetime(response.json()["date_revocation"]) == revoked_at
        revoked.refresh_from_db()
        assert revoked.date_revocation == revoked_at
        membre.refresh_from_db()
        assert membre.date_revocation is None
        assert RecrutementAgentTagModel.objects.by_members([membre.pk]).exists()
        assert _audit_logs() == []

    def test_revoke_agent_removes_team_roles_and_tags(
        self, authenticated_client, test_user
    ):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR,
            utilisateur=test_user,
        )
        autre_agent = OrganismeAgentDjangoFactory(
            organisme=organisme,
            role=AgentOrganismeRole.AGENT.value,
        ).agent
        membre_etiquete = RecrutementAgentDjangoFactory(
            recrutement__organisme=organisme, agent=autre_agent
        )
        RecrutementAgentTagDjangoFactory(recrutement_agent=membre_etiquete)
        membre_simple = RecrutementAgentDjangoFactory(
            recrutement__organisme=organisme, agent=autre_agent
        )
        ailleurs = RecrutementAgentDjangoFactory(agent=autre_agent)
        RecrutementAgentTagDjangoFactory(recrutement_agent=ailleurs)
        before = timezone.now()

        response = authenticated_client.put(
            _url(organisme.id),
            data={
                "agent_id": str(autre_agent.utilisateur_id),
                "role": AgentOrganismeRole.AGENT.value,
                "date_revocation": SENT_DATE,
            },
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK
        for membre in (membre_etiquete, membre_simple):
            membre.refresh_from_db()
            assert membre.date_revocation >= before
            assert membre.updated_at >= before
        assert not RecrutementAgentTagModel.objects.by_members(
            [membre_etiquete.pk, membre_simple.pk]
        ).exists()
        ailleurs.refresh_from_db()
        assert ailleurs.date_revocation is None
        assert RecrutementAgentTagModel.objects.by_members([ailleurs.pk]).exists()
        agent_id = str(autre_agent.utilisateur_id)
        assert sorted(_audit_logs()) == sorted(
            [
                (
                    "organisme",
                    organisme.id,
                    "AgentOrganismeRoleRevoque",
                    test_user.username,
                    {"type": "agent", "id": agent_id},
                ),
                (
                    "recrutement",
                    membre_etiquete.recrutement_id,
                    "AgentRecrutementRevoque",
                    test_user.username,
                    {"type": "agent", "id": agent_id, "cause": "revocation"},
                ),
                (
                    "recrutement",
                    membre_simple.recrutement_id,
                    "AgentRecrutementRevoque",
                    test_user.username,
                    {"type": "agent", "id": agent_id, "cause": "revocation"},
                ),
            ],
        )

    def test_revoke_agent_leaves_members_already_revoked_from_team_alone(
        self, authenticated_client, test_user
    ):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR,
            utilisateur=test_user,
        )
        autre_agent = OrganismeAgentDjangoFactory(
            organisme=organisme,
            role=AgentOrganismeRole.AGENT.value,
        ).agent
        retire_le = timezone.now()
        ancien_membre = RecrutementAgentDjangoFactory(
            recrutement__organisme=organisme,
            agent=autre_agent,
            date_revocation=retire_le,
        )
        RecrutementAgentTagDjangoFactory(recrutement_agent=ancien_membre)

        response = authenticated_client.put(
            _url(organisme.id),
            data={
                "agent_id": str(autre_agent.utilisateur_id),
                "role": AgentOrganismeRole.AGENT.value,
                "date_revocation": SENT_DATE,
            },
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK
        ancien_membre.refresh_from_db()
        assert ancien_membre.date_revocation == retire_le
        assert RecrutementAgentTagModel.objects.by_members([ancien_membre.pk]).exists()
        assert [row[0] for row in _audit_logs()] == ["organisme"]

    def test_revoke_agent_hidden_from_non_member(self, authenticated_client):
        organisme = OrganismeDjangoFactory()
        autre_agent = OrganismeAgentDjangoFactory(
            organisme=organisme,
            role=AgentOrganismeRole.AGENT.value,
        ).agent
        liaisons_before = _liaisons()

        response = authenticated_client.put(
            _url(organisme.id),
            data={
                "agent_id": str(autre_agent.utilisateur_id),
                "role": AgentOrganismeRole.AGENT.value,
                "date_revocation": SENT_DATE,
            },
            format="json",
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == NOT_FOUND
        assert _liaisons() == liaisons_before
        assert _audit_logs() == []

    def test_revoke_agent_hidden_from_membre(self, authenticated_client, test_user):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.AGENT,
            utilisateur=test_user,
        )
        autre_agent = OrganismeAgentDjangoFactory(
            organisme=organisme,
            role=AgentOrganismeRole.AGENT.value,
        ).agent
        liaisons_before = _liaisons()

        response = authenticated_client.put(
            _url(organisme.id),
            data={
                "agent_id": str(autre_agent.utilisateur_id),
                "role": AgentOrganismeRole.AGENT.value,
                "date_revocation": SENT_DATE,
            },
            format="json",
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == NOT_FOUND
        assert _liaisons() == liaisons_before
        assert _audit_logs() == []

    def test_revoke_agent_returns_404_when_not_attached(
        self, authenticated_client, test_user
    ):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR,
            utilisateur=test_user,
        )
        bare_agent = AgentDjangoFactory()
        liaisons_before = _liaisons()

        response = authenticated_client.put(
            _url(organisme.id),
            data={
                "agent_id": str(bare_agent.utilisateur_id),
                "role": AgentOrganismeRole.AGENT.value,
                "date_revocation": SENT_DATE,
            },
            format="json",
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == NOT_FOUND
        assert _liaisons() == liaisons_before
        assert _audit_logs() == []

    def test_revoke_agent_unknown_organisme_returns_404(self, authenticated_client):
        bare_agent = AgentDjangoFactory()

        response = authenticated_client.put(
            AGENTS_URL,
            data={
                "agent_id": str(bare_agent.utilisateur_id),
                "role": AgentOrganismeRole.AGENT.value,
                "date_revocation": SENT_DATE,
            },
            format="json",
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == NOT_FOUND
        assert _audit_logs() == []

    def test_update_own_role_is_forbidden(self, authenticated_client, test_user):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR,
            utilisateur=test_user,
        )
        _vieillir_liaison(organisme.id, test_user.username)
        liaison = OrganismeAgentModel.objects.get(
            organisme_id=organisme.id, agent_id=test_user.username
        )
        liaisons_before = _liaisons()

        response = authenticated_client.put(
            _url(organisme.id),
            data={
                "agent_id": str(test_user.username),
                "role": AgentOrganismeRole.AGENT.value,
            },
            format="json",
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert response.json() == OWN_ROLE_NOT_MODIFIABLE
        assert _liaisons() == liaisons_before
        updated_at = liaison.updated_at
        liaison.refresh_from_db()
        assert liaison.updated_at == updated_at
        assert _audit_logs() == []

    def test_revoke_own_role_is_forbidden(self, authenticated_client, test_user):
        agent, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR,
            utilisateur=test_user,
        )
        membre = RecrutementAgentDjangoFactory(
            recrutement__organisme=organisme, agent=agent
        )

        response = authenticated_client.put(
            _url(organisme.id),
            data={
                "agent_id": str(test_user.username),
                "role": AgentOrganismeRole.SUPERVISEUR.value,
                "date_revocation": SENT_DATE,
            },
            format="json",
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert response.json() == OWN_ROLE_NOT_MODIFIABLE
        assert OrganismeAgentModel.objects.filter(
            organisme_id=organisme.id,
            agent_id=test_user.username,
            role=AgentOrganismeRole.SUPERVISEUR.value,
            date_revocation__isnull=True,
        ).exists()
        membre.refresh_from_db()
        assert membre.date_revocation is None
        assert _audit_logs() == []

    def test_superviseur_demotes_another_superviseur(
        self, authenticated_client, test_user
    ):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR,
            utilisateur=test_user,
        )
        autre = OrganismeAgentDjangoFactory(
            organisme=organisme, role=AgentOrganismeRole.SUPERVISEUR.value
        )

        response = authenticated_client.put(
            _url(organisme.id),
            data={
                "agent_id": str(autre.agent_id),
                "role": AgentOrganismeRole.AGENT.value,
            },
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK
        autre.refresh_from_db()
        assert autre.role == AgentOrganismeRole.AGENT.value

    def test_superviseur_revokes_another_superviseur(
        self, authenticated_client, test_user
    ):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR,
            utilisateur=test_user,
        )
        autre = OrganismeAgentDjangoFactory(
            organisme=organisme, role=AgentOrganismeRole.SUPERVISEUR.value
        )

        response = authenticated_client.put(
            _url(organisme.id),
            data={
                "agent_id": str(autre.agent_id),
                "role": AgentOrganismeRole.SUPERVISEUR.value,
                "date_revocation": SENT_DATE,
            },
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK
        autre.refresh_from_db()
        assert autre.date_revocation is not None

    def test_staff_updates_own_role(self, api_client):
        staff = UtilisateurDjangoFactory(is_staff=True)
        api_client.force_login(staff)
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR,
            utilisateur=staff,
        )

        response = api_client.put(
            _url(organisme.id),
            data={
                "agent_id": str(staff.username),
                "role": AgentOrganismeRole.AGENT.value,
            },
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK
        assert OrganismeAgentModel.objects.filter(
            organisme_id=organisme.id,
            agent_id=staff.username,
            role=AgentOrganismeRole.AGENT.value,
        ).exists()

    def test_update_own_role_hidden_from_membre(self, authenticated_client, test_user):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.AGENT,
            utilisateur=test_user,
        )
        liaisons_before = _liaisons()

        response = authenticated_client.put(
            _url(organisme.id),
            data={
                "agent_id": str(test_user.username),
                "role": AgentOrganismeRole.SUPERVISEUR.value,
            },
            format="json",
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == NOT_FOUND
        assert _liaisons() == liaisons_before
        assert _audit_logs() == []


def _superviseur_organisme(test_user):
    _, organisme = create_organisme_with_agent(
        role=AgentOrganismeRole.SUPERVISEUR,
        utilisateur=test_user,
    )
    return organisme


def _agent_liaison(organisme, **kwargs):
    return OrganismeAgentDjangoFactory(
        organisme=organisme, role=AgentOrganismeRole.AGENT.value, **kwargs
    )


def _logged_actions():
    return sorted(AuditLogModel.objects.values_list("action", flat=True))


def _offre_role_details(agent_id, old_offre_role, offre_role):
    return {
        "type": "agent",
        "id": str(agent_id),
        "offre_role": offre_role,
        "old_offre_role": old_offre_role,
    }


class TestOrganismeAgentsOffreRole:
    def test_attach_publicateur_logs_the_offre_role(
        self, authenticated_client, test_user
    ):
        organisme = _superviseur_organisme(test_user)
        agent = AgentDjangoFactory()

        response = authenticated_client.post(
            _url(organisme.id),
            data={
                "email": agent.utilisateur.email,
                "role": AgentOrganismeRole.AGENT.value,
                "offre_role": "publicateur",
            },
            format="json",
        )

        assert response.status_code == status.HTTP_201_CREATED
        assert response.json()["offre_role"] == "publicateur"
        assert AuditLogModel.objects.get(
            action="AgentOrganismeRoleOffreModifie"
        ).details == _offre_role_details(agent.utilisateur_id, "lecteur", "publicateur")

    @pytest.mark.parametrize("method", ["post", "put"])
    def test_superviseur_cannot_be_given_an_offre_role(
        self, authenticated_client, test_user, method
    ):
        organisme = _superviseur_organisme(test_user)
        agent = AgentDjangoFactory()
        target = {
            "post": {"email": agent.utilisateur.email},
            "put": {"agent_id": str(agent.utilisateur_id)},
        }[method]
        liaisons_before = _liaisons()

        response = getattr(authenticated_client, method)(
            _url(organisme.id),
            data={
                **target,
                "role": AgentOrganismeRole.SUPERVISEUR.value,
                "offre_role": "publicateur",
            },
            format="json",
        )

        _assert_invalid(response, "offre_role")
        assert _liaisons() == liaisons_before
        assert _audit_logs() == []

    @pytest.mark.parametrize(
        "role,offre_role,sent,expected_offre_role,expected_events",
        [
            pytest.param(
                "agent",
                "lecteur",
                {"role": "agent", "offre_role": "redacteur"},
                "redacteur",
                [("AgentOrganismeRoleOffreModifie", "lecteur", "redacteur")],
                id="offre-role-alone",
            ),
            pytest.param(
                "agent",
                "publicateur",
                {"role": "agent"},
                "publicateur",
                [("AgentOrganismeRoleModifie", None, None)],
                id="offre-role-not-sent",
            ),
            pytest.param(
                "agent",
                "publicateur",
                {"role": "superviseur"},
                "lecteur",
                [("AgentOrganismeRoleModifie", None, None)],
                id="promotion",
            ),
            pytest.param(
                "superviseur",
                "lecteur",
                {"role": "agent"},
                "lecteur",
                [("AgentOrganismeRoleModifie", None, None)],
                id="demotion",
            ),
            pytest.param(
                "superviseur",
                "lecteur",
                {"role": "agent", "offre_role": "publicateur"},
                "publicateur",
                [
                    ("AgentOrganismeRoleModifie", None, None),
                    ("AgentOrganismeRoleOffreModifie", "lecteur", "publicateur"),
                ],
                id="demotion-with-offre-role",
            ),
        ],
    )
    def test_update_of_role_and_offre_role(
        self,
        authenticated_client,
        test_user,
        role,
        offre_role,
        sent,
        expected_offre_role,
        expected_events,
    ):
        organisme = _superviseur_organisme(test_user)
        liaison = OrganismeAgentDjangoFactory(
            organisme=organisme, role=role, offre_role=offre_role
        )

        response = authenticated_client.put(
            _url(organisme.id),
            data={"agent_id": str(liaison.agent_id), **sent},
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.json()["offre_role"] == expected_offre_role
        events = AuditLogModel.objects.order_by("action").values_list(
            "action", "details"
        )
        assert [
            (action, details.get("old_offre_role"), details.get("offre_role"))
            for action, details in events
        ] == expected_events

    def test_reactivation_as_publicateur_logs_the_offre_role(
        self, authenticated_client, test_user
    ):
        organisme = _superviseur_organisme(test_user)
        revoked = _agent_liaison(organisme, date_revocation=timezone.now())

        response = authenticated_client.post(
            _url(organisme.id),
            data={
                "email": revoked.agent.utilisateur.email,
                "role": AgentOrganismeRole.AGENT.value,
                "offre_role": "publicateur",
            },
            format="json",
        )

        assert response.status_code == status.HTTP_201_CREATED
        assert response.json()["offre_role"] == "publicateur"
        assert _logged_actions() == [
            "AgentOrganismeRoleAttache",
            "AgentOrganismeRoleOffreModifie",
        ]

    def test_revocation_resets_the_offre_role(self, authenticated_client, test_user):
        organisme = _superviseur_organisme(test_user)
        liaison = _agent_liaison(organisme, offre_role="publicateur")

        response = authenticated_client.put(
            _url(organisme.id),
            data={
                "agent_id": str(liaison.agent_id),
                "role": AgentOrganismeRole.AGENT.value,
                "date_revocation": SENT_DATE,
            },
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.json()["offre_role"] == "lecteur"
        liaison.refresh_from_db()
        assert liaison.offre_role == "lecteur"

    def test_offre_role_cannot_be_given_to_a_revoked_agent(
        self, authenticated_client, test_user
    ):
        organisme = _superviseur_organisme(test_user)
        revoked = _agent_liaison(organisme, date_revocation=timezone.now())
        liaisons_before = _liaisons()

        response = authenticated_client.put(
            _url(organisme.id),
            data={
                "agent_id": str(revoked.agent_id),
                "role": AgentOrganismeRole.AGENT.value,
                "offre_role": "redacteur",
            },
            format="json",
        )

        assert response.status_code == status.HTTP_409_CONFLICT
        assert response.json()["code"] == "agent_revoked"
        assert _liaisons() == liaisons_before
        assert _audit_logs() == []


class TestSoleResponsableRecrutementsView:
    def test_anonymous_access_is_unauthorized(self, api_client):
        url = _sole_responsable_url(ORGANISME_UUID, uuid4())

        assert api_client.get(url).status_code == status.HTTP_401_UNAUTHORIZED

    def test_lists_active_recrutements_of_which_agent_is_sole_responsable(
        self, authenticated_client, test_user
    ):
        organisme, agent = _organisme_with_agent(test_user)
        secretariat = RecrutementAgentDjangoFactory(
            agent=agent,
            role=RESPONSABLE,
            recrutement__organisme=organisme,
            recrutement__offre__title="Secrétaire de mairie",
        ).recrutement
        accueil = RecrutementAgentDjangoFactory(
            agent=agent,
            role=RESPONSABLE,
            recrutement__organisme=organisme,
            recrutement__offre__title="Chargé d'accueil",
        ).recrutement

        response = authenticated_client.get(
            _sole_responsable_url(organisme.id, agent.utilisateur_id)
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.json() == [
            {"uuid": str(accueil.offre_id), "title": "Chargé d'accueil"},
            {"uuid": str(secretariat.offre_id), "title": "Secrétaire de mairie"},
        ]

    def test_ignores_recrutement_with_another_responsable_even_pending(
        self, authenticated_client, test_user
    ):
        organisme, agent = _organisme_with_agent(test_user)
        recrutement = RecrutementAgentDjangoFactory(
            agent=agent, role=RESPONSABLE, recrutement__organisme=organisme
        ).recrutement
        invite = RecrutementAgentDjangoFactory(
            recrutement=recrutement,
            role=RESPONSABLE,
            agent__utilisateur__first_name="",
            agent__utilisateur__last_name="",
        )

        response = authenticated_client.get(
            _sole_responsable_url(organisme.id, agent.utilisateur_id)
        )

        assert invite.agent.pending
        assert response.status_code == status.HTTP_200_OK
        assert response.json() == []

    def test_lists_recrutement_whose_other_responsable_is_revoked(
        self, authenticated_client, test_user
    ):
        organisme, agent = _organisme_with_agent(test_user)
        recrutement = RecrutementAgentDjangoFactory(
            agent=agent, role=RESPONSABLE, recrutement__organisme=organisme
        ).recrutement
        RecrutementAgentDjangoFactory(
            recrutement=recrutement,
            role=RESPONSABLE,
            date_revocation=timezone.now(),
        )

        response = authenticated_client.get(
            _sole_responsable_url(organisme.id, agent.utilisateur_id)
        )

        assert response.status_code == status.HTTP_200_OK
        assert [entry["uuid"] for entry in response.json()] == [
            str(recrutement.offre_id)
        ]

    def test_ignores_archived_recrutement_and_other_organisme(
        self, authenticated_client, test_user
    ):
        organisme, agent = _organisme_with_agent(test_user)
        RecrutementAgentDjangoFactory(
            agent=agent,
            role=RESPONSABLE,
            recrutement__organisme=organisme,
            recrutement__offre_archivee=True,
        )
        RecrutementAgentDjangoFactory(agent=agent, role=RESPONSABLE)

        response = authenticated_client.get(
            _sole_responsable_url(organisme.id, agent.utilisateur_id)
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.json() == []

    def test_ignores_recrutement_where_agent_is_not_an_active_responsable(
        self, authenticated_client, test_user
    ):
        organisme, agent = _organisme_with_agent(test_user)
        for role in (
            AgentRecrutementRole.RECRUTEUR.value,
            AgentRecrutementRole.CONTRIBUTEUR.value,
        ):
            RecrutementAgentDjangoFactory(
                agent=agent, role=role, recrutement__organisme=organisme
            )
        RecrutementAgentDjangoFactory(
            agent=agent,
            role=RESPONSABLE,
            recrutement__organisme=organisme,
            date_revocation=timezone.now(),
        )

        response = authenticated_client.get(
            _sole_responsable_url(organisme.id, agent.utilisateur_id)
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.json() == []

    def test_hidden_from_membre(self, authenticated_client, test_user):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.AGENT,
            utilisateur=test_user,
        )
        agent = RecrutementAgentDjangoFactory(
            role=RESPONSABLE, recrutement__organisme=organisme
        ).agent
        OrganismeAgentDjangoFactory(organisme=organisme, agent=agent)

        response = authenticated_client.get(
            _sole_responsable_url(organisme.id, agent.utilisateur_id)
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == NOT_FOUND

    def test_hidden_from_non_member(self, authenticated_client):
        organisme = OrganismeDjangoFactory()
        agent = RecrutementAgentDjangoFactory(
            role=RESPONSABLE, recrutement__organisme=organisme
        ).agent
        OrganismeAgentDjangoFactory(organisme=organisme, agent=agent)

        response = authenticated_client.get(
            _sole_responsable_url(organisme.id, agent.utilisateur_id)
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == NOT_FOUND

    def test_unknown_organisme_returns_404(self, authenticated_client):
        response = authenticated_client.get(
            _sole_responsable_url(ORGANISME_UUID, uuid4())
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == NOT_FOUND

    def test_own_recrutements_are_forbidden(self, authenticated_client, test_user):
        agent, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR,
            utilisateur=test_user,
        )
        RecrutementAgentDjangoFactory(
            agent=agent, role=RESPONSABLE, recrutement__organisme=organisme
        )

        response = authenticated_client.get(
            _sole_responsable_url(organisme.id, test_user.username)
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert response.json() == OWN_ROLE_NOT_MODIFIABLE
