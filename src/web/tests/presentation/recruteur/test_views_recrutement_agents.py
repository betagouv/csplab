from datetime import UTC, datetime
from uuid import uuid4

import pytest
from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from rest_framework import status

from domain.recruteur.value_objects.roles import (
    AgentOrganismeRole,
    AgentRecrutementRole,
)
from infrastructure.django_apps.commons.enums import ObjectType
from infrastructure.django_apps.commons.models import AuditLogModel
from infrastructure.django_apps.recruteur.models.organisme import OrganismeAgentModel
from infrastructure.django_apps.recruteur.models.recrutement import (
    RecrutementAgentModel,
)
from infrastructure.django_apps.tag.models import TagCategory, TagColor
from infrastructure.django_apps.users.models import ProfilAgentModel, UserModel
from infrastructure.factories.identite.agent_django_factory import AgentDjangoFactory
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
    RecrutementDjangoFactory,
)
from infrastructure.factories.tag.tag_django_factory import (
    RecrutementAgentTagDjangoFactory,
    TagDjangoFactory,
)

UNSET = object()
NEW_AGENT_EMAIL = "marie.martin@example.com"

NOMBRE_AGENTS_ATTENDU = 2
NOMBRE_REQUETES_ATTENDU = (
    2  # authentification
    + 1  # organisme
    + 1  # agent's role
    + 1  # matching recrutement with organisme
    + 2  # pagination : count + page
    + 1  # prefetch tags_liaisons (tag via select_related)
)
NOMBRE_REQUETES_POST_ATTENDU = (
    2  # authentification
    + 1  # organisme
    + 1  # agent's role
    + 1  # matching recrutement with organisme
    + 1  # savepoint : service transaction
    + 1  # agent's profile and utilisateur
    + 1  # agent is not already a member
    + 1  # agent attached to organisme
    + 3  # update_or_create : savepoint, lookup, savepoint
    + 1  # insert recrutement_agent
    + 2  # release : create, update_or_create
    + 1  # audit log : insert
    + 1  # release : service transaction
    + 1  # serializer : tags
)
_ACTIONS_SUR_MEMBRE = ["update_recrutement_agent", "revoke_recrutement_agent"]


def _url(organisme_uuid, recrutement_uuid):
    return reverse(
        "recruteur:organisme_recrutement_parametres_agents",
        kwargs={"organisme_uuid": organisme_uuid, "recrutement_uuid": recrutement_uuid},
    )


def _unknown_organisme_ids(organisme):
    return uuid4(), uuid4()


def _unknown_recrutement_ids(organisme):
    return organisme.id, uuid4()


def _recrutement_from_another_organisme_ids(organisme):
    autre_organisme = OrganismeDjangoFactory()
    recrutement = RecrutementDjangoFactory(organisme=autre_organisme)
    return organisme.id, recrutement.pk


def _responsable_non_superviseur(test_user):
    agent, organisme = create_organisme_with_agent(
        role=AgentOrganismeRole.AGENT, utilisateur=test_user
    )
    recrutement = RecrutementDjangoFactory(organisme=organisme)
    RecrutementAgentDjangoFactory(
        recrutement=recrutement,
        agent=agent,
        role=AgentRecrutementRole.RESPONSABLE.value,
    )
    return organisme, recrutement, agent


def _membre(organisme, recrutement, role):
    agent = _agent_a_ajouter(organisme, deja_rattache=True)
    RecrutementAgentDjangoFactory(recrutement=recrutement, agent=agent, role=role.value)
    return agent


def _revocation(agent, role):
    return {
        **_payload(agent, role),
        "date_revocation_recrutement": datetime.now(UTC),
    }


def _role_et_revocation(recrutement, agent):
    membre = RecrutementAgentModel.objects.get(recrutement=recrutement, agent=agent)
    return membre.role, membre.date_revocation


def _agent_a_ajouter(organisme, *, deja_rattache):
    if deja_rattache:
        return OrganismeAgentDjangoFactory(
            organisme=organisme, role=AgentOrganismeRole.AGENT.value
        ).agent
    return AgentDjangoFactory()


def _payload(agent, role):
    return {"agent_id": str(agent.utilisateur_id), "recrutement_role": role.value}


def _add_payload(agent, role):
    return {"email": agent.utilisateur.email, "recrutement_role": role.value}


class TestRecrutementAgentsView:
    def test_anonymous_access_is_unauthorized(self, api_client):
        response = api_client.get(_url(uuid4(), uuid4()))

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_staff_can_list_without_organisme_role(self, api_client):
        staff_user = UtilisateurDjangoFactory(is_staff=True)
        api_client.force_login(staff_user)
        organisme = OrganismeDjangoFactory()
        recrutement = RecrutementDjangoFactory(organisme=organisme)

        response = api_client.get(_url(organisme.id, recrutement.pk))

        assert response.status_code == status.HTTP_200_OK

    @pytest.mark.parametrize(
        "role",
        [AgentOrganismeRole.AGENT, None],
        ids=["membre_role", "no_organisme_role"],
    )
    def test_is_forbidden_for(self, authenticated_client, test_user, role):
        if role is None:
            organisme = OrganismeDjangoFactory()
        else:
            _, organisme = create_organisme_with_agent(role=role, utilisateur=test_user)
        recrutement = RecrutementDjangoFactory(organisme=organisme)

        response = authenticated_client.get(_url(organisme.id, recrutement.pk))

        assert response.status_code == status.HTTP_403_FORBIDDEN

    @pytest.mark.parametrize(
        "build_ids",
        [
            _unknown_organisme_ids,
            _unknown_recrutement_ids,
            _recrutement_from_another_organisme_ids,
        ],
        ids=[
            "unknown_organisme",
            "unknown_recrutement",
            "recrutement_from_another_organisme",
        ],
    )
    def test_returns_404_for(self, authenticated_client, test_user, build_ids):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR,
            utilisateur=test_user,
        )
        organisme_uuid, recrutement_uuid = build_ids(organisme)

        response = authenticated_client.get(_url(organisme_uuid, recrutement_uuid))

        assert response.status_code == status.HTTP_404_NOT_FOUND


class TestRecrutementAgentsViewDbVerified:
    def test_responsable_lists_recrutement_agents(
        self, authenticated_client, test_user
    ):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR,
            utilisateur=test_user,
        )
        membre = AgentDjangoFactory()
        recrutement = RecrutementDjangoFactory(
            organisme=organisme,
            agent_link__agent=membre,
            agent_link__role=AgentRecrutementRole.RESPONSABLE.value,
        )

        response = authenticated_client.get(_url(organisme.id, recrutement.pk))

        assert response.status_code == status.HTTP_200_OK
        body = response.json()
        assert body["count"] == 1
        assert body["results"] == [
            {
                "uuid": str(membre.utilisateur_id),
                "nom": membre.utilisateur.last_name,
                "prenom": membre.utilisateur.first_name,
                "poste": membre.intitule_poste,
                "email": membre.utilisateur.email,
                "pending": False,
                "recrutement_role": AgentRecrutementRole.RESPONSABLE.value,
                "tags": [],
                "authorized_actions": _ACTIONS_SUR_MEMBRE,
            }
        ]

    def test_lists_each_agent_tags(self, authenticated_client, test_user):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR,
            utilisateur=test_user,
        )
        etiquete = AgentDjangoFactory()
        recrutement = RecrutementDjangoFactory(
            organisme=organisme, agent_link__agent=etiquete
        )
        RecrutementAgentDjangoFactory(recrutement=recrutement)
        membre_etiquete = RecrutementAgentModel.objects.get(
            recrutement=recrutement, agent=etiquete
        )
        tag = TagDjangoFactory(
            organisme=organisme,
            category=TagCategory.RECRUTEMENT_AGENT,
            name="Pilote",
            color=TagColor.VERT,
        )
        RecrutementAgentTagDjangoFactory(recrutement_agent=membre_etiquete, tag=tag)

        response = authenticated_client.get(_url(organisme.id, recrutement.pk))

        assert response.status_code == status.HTTP_200_OK
        assert [r["tags"] for r in response.json()["results"]] == [
            [{"uuid": str(tag.id), "name": "Pilote", "color": "vert"}],
            [],
        ]

    def test_lists_every_agent_of_the_recrutement(
        self, authenticated_client, test_user
    ):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR,
            utilisateur=test_user,
        )
        recrutement = RecrutementDjangoFactory(organisme=organisme)
        RecrutementAgentDjangoFactory(
            recrutement=recrutement, role=AgentRecrutementRole.CONTRIBUTEUR.value
        )

        response = authenticated_client.get(_url(organisme.id, recrutement.pk))

        assert response.status_code == status.HTTP_200_OK
        results = response.json()["results"]
        assert len(results) == NOMBRE_AGENTS_ATTENDU
        assert {r["recrutement_role"] for r in results} == {
            AgentRecrutementRole.CONTRIBUTEUR.value
        }

    def test_does_not_trigger_n_plus_one_queries(
        self, authenticated_client, test_user, django_assert_num_queries
    ):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR,
            utilisateur=test_user,
        )
        recrutement = RecrutementDjangoFactory(organisme=organisme)
        for membre in RecrutementAgentDjangoFactory.create_batch(
            5, recrutement=recrutement
        ):
            RecrutementAgentTagDjangoFactory(recrutement_agent=membre)

        with django_assert_num_queries(NOMBRE_REQUETES_ATTENDU):
            response = authenticated_client.get(_url(organisme.id, recrutement.pk))

        assert response.status_code == status.HTTP_200_OK


class TestRecrutementAgentsViewPost:
    def test_anonymous_access_is_unauthorized(self, api_client):
        payload = {
            "email": NEW_AGENT_EMAIL,
            "recrutement_role": AgentRecrutementRole.RECRUTEUR.value,
        }

        response = api_client.post(_url(uuid4(), uuid4()), payload)

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_returns_400_for_invalid_role(self, authenticated_client):
        payload = {"email": NEW_AGENT_EMAIL, "recrutement_role": "inconnu"}

        response = authenticated_client.post(_url(uuid4(), uuid4()), payload)

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_returns_400_for_missing_email(self, authenticated_client):
        payload = {"recrutement_role": AgentRecrutementRole.RECRUTEUR.value}

        response = authenticated_client.post(_url(uuid4(), uuid4()), payload)

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_returns_201_with_recrutement_agent_shape_for_valid_payload(
        self, authenticated_client, test_user
    ):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR, utilisateur=test_user
        )
        membre = OrganismeAgentDjangoFactory(
            organisme=organisme, role=AgentOrganismeRole.AGENT.value
        ).agent
        recrutement = RecrutementDjangoFactory(organisme=organisme)
        payload = {
            "email": membre.utilisateur.email,
            "recrutement_role": AgentRecrutementRole.RECRUTEUR.value,
        }

        response = authenticated_client.post(
            _url(organisme.id, recrutement.pk), payload
        )

        assert response.status_code == status.HTTP_201_CREATED
        assert response.json() == {
            "uuid": str(membre.utilisateur_id),
            "nom": membre.utilisateur.last_name,
            "prenom": membre.utilisateur.first_name,
            "poste": membre.intitule_poste,
            "email": membre.utilisateur.email,
            "pending": False,
            "recrutement_role": AgentRecrutementRole.RECRUTEUR.value,
            "tags": [],
            "authorized_actions": _ACTIONS_SUR_MEMBRE,
        }
        assert RecrutementAgentModel.objects.filter(
            recrutement=recrutement, agent=membre
        ).exists()

    def test_does_not_replay_the_permission_checks_for_the_authorized_actions(
        self, authenticated_client, test_user, django_assert_num_queries
    ):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR, utilisateur=test_user
        )
        membre = OrganismeAgentDjangoFactory(
            organisme=organisme, role=AgentOrganismeRole.AGENT.value
        ).agent
        recrutement = RecrutementDjangoFactory(organisme=organisme)
        payload = {
            "email": membre.utilisateur.email,
            "recrutement_role": AgentRecrutementRole.RECRUTEUR.value,
        }

        with django_assert_num_queries(NOMBRE_REQUETES_POST_ATTENDU):
            response = authenticated_client.post(
                _url(organisme.id, recrutement.pk), payload
            )

        assert response.status_code == status.HTTP_201_CREATED

    def test_staff_can_add_agent_without_organisme_role(self, api_client):
        staff_user = UtilisateurDjangoFactory(is_staff=True)
        api_client.force_login(staff_user)
        organisme = OrganismeDjangoFactory()
        membre = OrganismeAgentDjangoFactory(
            organisme=organisme, role=AgentOrganismeRole.AGENT.value
        ).agent
        recrutement = RecrutementDjangoFactory(organisme=organisme)
        payload = {
            "email": membre.utilisateur.email,
            "recrutement_role": AgentRecrutementRole.CONTRIBUTEUR.value,
        }

        response = api_client.post(_url(organisme.id, recrutement.pk), payload)

        assert response.status_code == status.HTTP_201_CREATED

    @pytest.mark.parametrize(
        "role",
        [AgentOrganismeRole.AGENT, None],
        ids=["membre_role", "no_organisme_role"],
    )
    def test_is_forbidden_for(self, authenticated_client, test_user, role):
        if role is None:
            organisme = OrganismeDjangoFactory()
        else:
            _, organisme = create_organisme_with_agent(role=role, utilisateur=test_user)
        membre = OrganismeAgentDjangoFactory(
            organisme=organisme, role=AgentOrganismeRole.AGENT.value
        ).agent
        recrutement = RecrutementDjangoFactory(organisme=organisme)
        payload = {
            "email": membre.utilisateur.email,
            "recrutement_role": AgentRecrutementRole.CONTRIBUTEUR.value,
        }

        response = authenticated_client.post(
            _url(organisme.id, recrutement.pk), payload
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN

    @pytest.mark.parametrize(
        "build_ids",
        [
            _unknown_organisme_ids,
            _unknown_recrutement_ids,
            _recrutement_from_another_organisme_ids,
        ],
        ids=[
            "unknown_organisme",
            "unknown_recrutement",
            "recrutement_from_another_organisme",
        ],
    )
    def test_returns_404_for_organisme_or_recrutement(
        self, authenticated_client, test_user, build_ids
    ):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR, utilisateur=test_user
        )
        organisme_uuid, recrutement_uuid = build_ids(organisme)
        payload = {
            "email": NEW_AGENT_EMAIL,
            "recrutement_role": AgentRecrutementRole.CONTRIBUTEUR.value,
        }

        response = authenticated_client.post(
            _url(organisme_uuid, recrutement_uuid), payload
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_returns_400_for_an_email_longer_than_the_account_allows(
        self, authenticated_client, test_user
    ):
        organisme, recrutement, _ = _responsable_non_superviseur(test_user)
        email = f"marie@{'a' * 60}.{'b' * 60}.{'c' * 60}.{'d' * 60}.example.com"

        response = authenticated_client.post(
            _url(organisme.id, recrutement.pk),
            {
                "email": email,
                "recrutement_role": AgentRecrutementRole.RECRUTEUR.value,
            },
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_responsable_adds_a_person_without_account(
        self, authenticated_client, test_user
    ):
        organisme, recrutement, _ = _responsable_non_superviseur(test_user)

        response = authenticated_client.post(
            _url(organisme.id, recrutement.pk),
            {
                "email": NEW_AGENT_EMAIL,
                "recrutement_role": AgentRecrutementRole.RECRUTEUR.value,
            },
        )

        assert response.status_code == status.HTTP_201_CREATED
        assert response.json()["email"] == NEW_AGENT_EMAIL
        assert response.json()["pending"] is True
        agent = ProfilAgentModel.objects.get(utilisateur__email=NEW_AGENT_EMAIL)
        assert OrganismeAgentModel.objects.filter(
            organisme=organisme, agent=agent
        ).exists()
        assert RecrutementAgentModel.objects.filter(
            recrutement=recrutement, agent=agent
        ).exists()

    def test_creates_no_account_when_the_role_cannot_be_granted(
        self, authenticated_client, test_user
    ):
        organisme, recrutement, _ = _responsable_non_superviseur(test_user)

        response = authenticated_client.post(
            _url(organisme.id, recrutement.pk),
            {
                "email": NEW_AGENT_EMAIL,
                "recrutement_role": AgentRecrutementRole.RESPONSABLE.value,
            },
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert not UserModel.objects.filter(email=NEW_AGENT_EMAIL).exists()

    def test_attaches_agent_to_organisme_when_not_attached(
        self, authenticated_client, test_user
    ):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR, utilisateur=test_user
        )
        bare_agent = AgentDjangoFactory()
        recrutement = RecrutementDjangoFactory(organisme=organisme)
        payload = {
            "email": bare_agent.utilisateur.email,
            "recrutement_role": AgentRecrutementRole.CONTRIBUTEUR.value,
        }

        response = authenticated_client.post(
            _url(organisme.id, recrutement.pk), payload
        )

        assert response.status_code == status.HTTP_201_CREATED
        assert (
            OrganismeAgentModel.objects.get(organisme=organisme, agent=bare_agent).role
            == AgentOrganismeRole.AGENT.value
        )
        assert RecrutementAgentModel.objects.filter(
            recrutement=recrutement, agent=bare_agent
        ).exists()

    def test_returns_409_when_agent_already_member_of_recrutement(
        self, authenticated_client, test_user
    ):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR, utilisateur=test_user
        )
        recrutement = RecrutementDjangoFactory(organisme=organisme)
        deja_membre = RecrutementAgentModel.objects.get(recrutement=recrutement).agent
        OrganismeAgentDjangoFactory(
            organisme=organisme, agent=deja_membre, role=AgentOrganismeRole.AGENT.value
        )
        payload = {
            "email": deja_membre.utilisateur.email,
            "recrutement_role": AgentRecrutementRole.CONTRIBUTEUR.value,
        }

        response = authenticated_client.post(
            _url(organisme.id, recrutement.pk), payload
        )

        assert response.status_code == status.HTTP_409_CONFLICT

    @pytest.mark.parametrize(
        "role",
        [AgentRecrutementRole.RECRUTEUR, AgentRecrutementRole.CONTRIBUTEUR],
    )
    @pytest.mark.parametrize("deja_rattache", [True, False], ids=["membre", "neuf"])
    def test_responsable_adds_agent_with_allowed_role(
        self, authenticated_client, test_user, role, deja_rattache
    ):
        organisme, recrutement, _ = _responsable_non_superviseur(test_user)
        agent = _agent_a_ajouter(organisme, deja_rattache=deja_rattache)

        response = authenticated_client.post(
            _url(organisme.id, recrutement.pk), _add_payload(agent, role)
        )

        assert response.status_code == status.HTTP_201_CREATED
        assert (
            RecrutementAgentModel.objects.get(recrutement=recrutement, agent=agent).role
            == role.value
        )
        assert (
            OrganismeAgentModel.objects.get(organisme=organisme, agent=agent).role
            == AgentOrganismeRole.AGENT.value
        )

    @pytest.mark.parametrize("deja_rattache", [True, False], ids=["membre", "neuf"])
    def test_responsable_cannot_grant_responsable_role(
        self, authenticated_client, test_user, deja_rattache
    ):
        organisme, recrutement, _ = _responsable_non_superviseur(test_user)
        agent = _agent_a_ajouter(organisme, deja_rattache=deja_rattache)

        response = authenticated_client.post(
            _url(organisme.id, recrutement.pk),
            _add_payload(agent, AgentRecrutementRole.RESPONSABLE),
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert not RecrutementAgentModel.objects.filter(
            recrutement=recrutement, agent=agent
        ).exists()
        assert (
            OrganismeAgentModel.objects.filter(
                organisme=organisme, agent=agent
            ).exists()
            is deja_rattache
        )

    def test_responsable_cannot_reattach_revoked_organisme_agent(
        self, authenticated_client, test_user
    ):
        organisme, recrutement, _ = _responsable_non_superviseur(test_user)
        revoque = OrganismeAgentDjangoFactory(
            organisme=organisme,
            role=AgentOrganismeRole.AGENT.value,
            date_revocation=datetime.now(UTC),
        ).agent

        response = authenticated_client.post(
            _url(organisme.id, recrutement.pk),
            _add_payload(revoque, AgentRecrutementRole.RECRUTEUR),
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert OrganismeAgentModel.objects.get(
            organisme=organisme, agent=revoque
        ).date_revocation
        assert not RecrutementAgentModel.objects.filter(
            recrutement=recrutement, agent=revoque
        ).exists()

    def test_superviseur_reattaches_revoked_agent_as_responsable(
        self, authenticated_client, test_user
    ):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR, utilisateur=test_user
        )
        recrutement = RecrutementDjangoFactory(organisme=organisme)
        revoque = OrganismeAgentDjangoFactory(
            organisme=organisme,
            role=AgentOrganismeRole.AGENT.value,
            date_revocation=datetime.now(UTC),
        ).agent

        response = authenticated_client.post(
            _url(organisme.id, recrutement.pk),
            _add_payload(revoque, AgentRecrutementRole.RESPONSABLE),
        )

        assert response.status_code == status.HTTP_201_CREATED
        assert (
            OrganismeAgentModel.objects.get(
                organisme=organisme, agent=revoque
            ).date_revocation
            is None
        )
        assert (
            RecrutementAgentModel.objects.get(
                recrutement=recrutement, agent=revoque
            ).role
            == AgentRecrutementRole.RESPONSABLE.value
        )

    def test_staff_can_add_agent_as_responsable(self, api_client):
        api_client.force_login(UtilisateurDjangoFactory(is_staff=True))
        organisme = OrganismeDjangoFactory()
        membre = OrganismeAgentDjangoFactory(
            organisme=organisme, role=AgentOrganismeRole.AGENT.value
        ).agent
        recrutement = RecrutementDjangoFactory(organisme=organisme)

        response = api_client.post(
            _url(organisme.id, recrutement.pk),
            _add_payload(membre, AgentRecrutementRole.RESPONSABLE),
        )

        assert response.status_code == status.HTTP_201_CREATED
        assert response.json()["authorized_actions"] == _ACTIONS_SUR_MEMBRE


class TestRecrutementAgentsViewPut:
    def test_anonymous_access_is_unauthorized(self, api_client):
        payload = {
            "agent_id": str(uuid4()),
            "recrutement_role": AgentRecrutementRole.RECRUTEUR.value,
        }

        response = api_client.put(_url(uuid4(), uuid4()), payload)

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_returns_400_for_invalid_role(self, authenticated_client):
        payload = {"agent_id": str(uuid4()), "recrutement_role": "inconnu"}

        response = authenticated_client.put(_url(uuid4(), uuid4()), payload)

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_returns_400_for_missing_agent_id(self, authenticated_client):
        payload = {"recrutement_role": AgentRecrutementRole.RECRUTEUR.value}

        response = authenticated_client.put(_url(uuid4(), uuid4()), payload)

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_returns_400_for_invalid_date_revocation_recrutement(
        self, authenticated_client
    ):
        payload = {
            "agent_id": str(uuid4()),
            "recrutement_role": AgentRecrutementRole.RECRUTEUR.value,
            "date_revocation_recrutement": "invalide",
        }

        response = authenticated_client.put(_url(uuid4(), uuid4()), payload)

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_responsable_revokes_agent(self, authenticated_client, test_user):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR, utilisateur=test_user
        )
        membre = OrganismeAgentDjangoFactory(
            organisme=organisme, role=AgentOrganismeRole.AGENT.value
        ).agent
        recrutement = RecrutementDjangoFactory(organisme=organisme)
        RecrutementAgentDjangoFactory(
            recrutement=recrutement,
            agent=membre,
            role=AgentRecrutementRole.CONTRIBUTEUR.value,
        )
        payload = {
            "agent_id": str(membre.utilisateur_id),
            "recrutement_role": AgentRecrutementRole.CONTRIBUTEUR.value,
            "date_revocation_recrutement": datetime.now(UTC),
        }

        response = authenticated_client.put(
            _url(organisme.id, recrutement.pk), payload, format="json"
        )

        assert response.status_code == status.HTTP_200_OK
        body = response.json()
        assert body["agent_id"] == str(membre.utilisateur_id)
        assert (
            RecrutementAgentModel.objects.get(
                recrutement=recrutement, agent=membre
            ).date_revocation
            is not None
        )
        (log,) = AuditLogModel.objects.filter(object_type=ObjectType.RECRUTEMENT)
        assert log.action == "AgentRecrutementRevoque"
        assert log.details == {"type": "agent", "id": str(membre.utilisateur_id)}

    def test_staff_can_revoke_agent_without_organisme_role(self, api_client):
        staff_user = UtilisateurDjangoFactory(is_staff=True)
        api_client.force_login(staff_user)
        organisme = OrganismeDjangoFactory()
        membre = OrganismeAgentDjangoFactory(
            organisme=organisme, role=AgentOrganismeRole.AGENT.value
        ).agent
        recrutement = RecrutementDjangoFactory(organisme=organisme)
        RecrutementAgentDjangoFactory(
            recrutement=recrutement,
            agent=membre,
            role=AgentRecrutementRole.CONTRIBUTEUR.value,
        )
        payload = {
            "agent_id": str(membre.utilisateur_id),
            "recrutement_role": AgentRecrutementRole.CONTRIBUTEUR.value,
            "date_revocation_recrutement": datetime.now(UTC),
        }

        response = api_client.put(
            _url(organisme.id, recrutement.pk), payload, format="json"
        )

        assert response.status_code == status.HTTP_200_OK

    @pytest.mark.parametrize(
        "role",
        [AgentOrganismeRole.AGENT, None],
        ids=["membre_role", "no_organisme_role"],
    )
    def test_is_forbidden_to_revoke_for(self, authenticated_client, test_user, role):
        if role is None:
            organisme = OrganismeDjangoFactory()
        else:
            _, organisme = create_organisme_with_agent(role=role, utilisateur=test_user)
        membre = OrganismeAgentDjangoFactory(
            organisme=organisme, role=AgentOrganismeRole.AGENT.value
        ).agent
        recrutement = RecrutementDjangoFactory(organisme=organisme)
        RecrutementAgentDjangoFactory(
            recrutement=recrutement,
            agent=membre,
            role=AgentRecrutementRole.CONTRIBUTEUR.value,
        )
        payload = {
            "agent_id": str(membre.utilisateur_id),
            "recrutement_role": AgentRecrutementRole.CONTRIBUTEUR.value,
            "date_revocation_recrutement": datetime.now(UTC),
        }

        response = authenticated_client.put(
            _url(organisme.id, recrutement.pk), payload, format="json"
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN

    @pytest.mark.parametrize(
        "build_ids",
        [
            _unknown_organisme_ids,
            _unknown_recrutement_ids,
            _recrutement_from_another_organisme_ids,
        ],
        ids=[
            "unknown_organisme",
            "unknown_recrutement",
            "recrutement_from_another_organisme",
        ],
    )
    def test_returns_404_to_revoke_for_organisme_or_recrutement(
        self, authenticated_client, test_user, build_ids
    ):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR, utilisateur=test_user
        )
        organisme_uuid, recrutement_uuid = build_ids(organisme)
        payload = {
            "agent_id": str(uuid4()),
            "recrutement_role": AgentRecrutementRole.CONTRIBUTEUR.value,
            "date_revocation_recrutement": datetime.now(UTC),
        }

        response = authenticated_client.put(
            _url(organisme_uuid, recrutement_uuid), payload, format="json"
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_returns_404_when_agent_to_revoke_is_not_attached_to_organisme(
        self, authenticated_client, test_user
    ):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR, utilisateur=test_user
        )
        bare_agent = AgentDjangoFactory()
        recrutement = RecrutementDjangoFactory(organisme=organisme)
        payload = {
            "agent_id": str(bare_agent.utilisateur_id),
            "recrutement_role": AgentRecrutementRole.CONTRIBUTEUR.value,
            "date_revocation_recrutement": datetime.now(UTC),
        }

        response = authenticated_client.put(
            _url(organisme.id, recrutement.pk), payload, format="json"
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_returns_404_when_agent_to_revoke_is_not_member_of_recrutement(
        self, authenticated_client, test_user
    ):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR, utilisateur=test_user
        )
        membre = OrganismeAgentDjangoFactory(
            organisme=organisme, role=AgentOrganismeRole.AGENT.value
        ).agent
        recrutement = RecrutementDjangoFactory(organisme=organisme)
        payload = {
            "agent_id": str(membre.utilisateur_id),
            "recrutement_role": AgentRecrutementRole.CONTRIBUTEUR.value,
            "date_revocation_recrutement": datetime.now(UTC),
        }

        response = authenticated_client.put(
            _url(organisme.id, recrutement.pk), payload, format="json"
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_revoked_agent_does_not_appear_in_recrutement_agents_list(
        self, authenticated_client, test_user
    ):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR, utilisateur=test_user
        )
        revoked_membre = OrganismeAgentDjangoFactory(
            organisme=organisme, role=AgentOrganismeRole.AGENT.value
        ).agent
        active_membre = OrganismeAgentDjangoFactory(
            organisme=organisme, role=AgentOrganismeRole.AGENT.value
        ).agent
        recrutement = RecrutementDjangoFactory(
            organisme=organisme,
            agent_link__agent=active_membre,
            agent_link__role=AgentRecrutementRole.CONTRIBUTEUR.value,
        )
        RecrutementAgentDjangoFactory(
            recrutement=recrutement,
            agent=revoked_membre,
            role=AgentRecrutementRole.CONTRIBUTEUR.value,
        )
        payload = {
            "agent_id": str(revoked_membre.utilisateur_id),
            "recrutement_role": AgentRecrutementRole.CONTRIBUTEUR.value,
            "date_revocation_recrutement": datetime.now(UTC),
        }

        revoke_response = authenticated_client.put(
            _url(organisme.id, recrutement.pk), payload, format="json"
        )
        assert revoke_response.status_code == status.HTTP_200_OK

        list_response = authenticated_client.get(_url(organisme.id, recrutement.pk))

        uuids = {r["uuid"] for r in list_response.json()["results"]}
        assert str(revoked_membre.utilisateur_id) not in uuids
        assert str(active_membre.utilisateur_id) in uuids

    def test_responsable_updates_agent_role(self, authenticated_client, test_user):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR, utilisateur=test_user
        )
        membre = OrganismeAgentDjangoFactory(
            organisme=organisme, role=AgentOrganismeRole.AGENT.value
        ).agent
        recrutement = RecrutementDjangoFactory(organisme=organisme)
        RecrutementAgentDjangoFactory(
            recrutement=recrutement,
            agent=membre,
            role=AgentRecrutementRole.CONTRIBUTEUR.value,
        )
        payload = {
            "agent_id": str(membre.utilisateur_id),
            "recrutement_role": AgentRecrutementRole.RECRUTEUR.value,
        }

        response = authenticated_client.put(_url(organisme.id, recrutement.pk), payload)

        assert response.status_code == status.HTTP_200_OK
        body = response.json()
        assert body["agent_id"] == str(membre.utilisateur_id)
        assert body["recrutement_role"] == AgentRecrutementRole.RECRUTEUR.value
        assert (
            RecrutementAgentModel.objects.get(
                recrutement=recrutement, agent=membre
            ).role
            == AgentRecrutementRole.RECRUTEUR.value
        )

    @pytest.mark.parametrize(
        ("role", "details_attendus"),
        [
            (
                AgentRecrutementRole.RECRUTEUR,
                {"role": "recruteur", "old_role": "contributeur"},
            ),
            (AgentRecrutementRole.CONTRIBUTEUR, {"role": "contributeur"}),
        ],
    )
    def test_responsable_updates_agent_to_allowed_role(
        self, authenticated_client, test_user, role, details_attendus
    ):
        organisme, recrutement, _ = _responsable_non_superviseur(test_user)
        membre = OrganismeAgentDjangoFactory(
            organisme=organisme, role=AgentOrganismeRole.AGENT.value
        ).agent
        RecrutementAgentDjangoFactory(
            recrutement=recrutement,
            agent=membre,
            role=AgentRecrutementRole.CONTRIBUTEUR.value,
        )

        response = authenticated_client.put(
            _url(organisme.id, recrutement.pk), _payload(membre, role)
        )

        assert response.status_code == status.HTTP_200_OK
        assert (
            RecrutementAgentModel.objects.get(
                recrutement=recrutement, agent=membre
            ).role
            == role.value
        )
        (log,) = AuditLogModel.objects.filter(
            object_type=ObjectType.RECRUTEMENT,
            details__id=str(membre.utilisateur_id),
        )
        assert log.details == {
            "type": "agent",
            "id": str(membre.utilisateur_id),
            **details_attendus,
        }

    def test_responsable_cannot_update_agent_to_responsable(
        self, authenticated_client, test_user
    ):
        organisme, recrutement, _ = _responsable_non_superviseur(test_user)
        membre = OrganismeAgentDjangoFactory(
            organisme=organisme, role=AgentOrganismeRole.AGENT.value
        ).agent
        RecrutementAgentDjangoFactory(
            recrutement=recrutement,
            agent=membre,
            role=AgentRecrutementRole.CONTRIBUTEUR.value,
        )

        response = authenticated_client.put(
            _url(organisme.id, recrutement.pk),
            _payload(membre, AgentRecrutementRole.RESPONSABLE),
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert (
            RecrutementAgentModel.objects.get(
                recrutement=recrutement, agent=membre
            ).role
            == AgentRecrutementRole.CONTRIBUTEUR.value
        )

    def test_superviseur_updates_agent_to_responsable(
        self, authenticated_client, test_user
    ):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR, utilisateur=test_user
        )
        membre = OrganismeAgentDjangoFactory(
            organisme=organisme, role=AgentOrganismeRole.AGENT.value
        ).agent
        recrutement = RecrutementDjangoFactory(organisme=organisme)
        RecrutementAgentDjangoFactory(
            recrutement=recrutement,
            agent=membre,
            role=AgentRecrutementRole.CONTRIBUTEUR.value,
        )

        response = authenticated_client.put(
            _url(organisme.id, recrutement.pk),
            _payload(membre, AgentRecrutementRole.RESPONSABLE),
        )

        assert response.status_code == status.HTTP_200_OK
        assert (
            RecrutementAgentModel.objects.get(
                recrutement=recrutement, agent=membre
            ).role
            == AgentRecrutementRole.RESPONSABLE.value
        )

    def test_staff_can_update_agent_without_organisme_role(self, api_client):
        staff_user = UtilisateurDjangoFactory(is_staff=True)
        api_client.force_login(staff_user)
        organisme = OrganismeDjangoFactory()
        membre = OrganismeAgentDjangoFactory(
            organisme=organisme, role=AgentOrganismeRole.AGENT.value
        ).agent
        recrutement = RecrutementDjangoFactory(organisme=organisme)
        RecrutementAgentDjangoFactory(
            recrutement=recrutement,
            agent=membre,
            role=AgentRecrutementRole.CONTRIBUTEUR.value,
        )
        payload = {
            "agent_id": str(membre.utilisateur_id),
            "recrutement_role": AgentRecrutementRole.RECRUTEUR.value,
        }

        response = api_client.put(_url(organisme.id, recrutement.pk), payload)

        assert response.status_code == status.HTTP_200_OK

    @pytest.mark.parametrize(
        "role",
        [AgentOrganismeRole.AGENT, None],
        ids=["membre_role", "no_organisme_role"],
    )
    def test_is_forbidden_for(self, authenticated_client, test_user, role):
        if role is None:
            organisme = OrganismeDjangoFactory()
        else:
            _, organisme = create_organisme_with_agent(role=role, utilisateur=test_user)
        membre = OrganismeAgentDjangoFactory(
            organisme=organisme, role=AgentOrganismeRole.AGENT.value
        ).agent
        recrutement = RecrutementDjangoFactory(organisme=organisme)
        RecrutementAgentDjangoFactory(
            recrutement=recrutement,
            agent=membre,
            role=AgentRecrutementRole.CONTRIBUTEUR.value,
        )
        payload = {
            "agent_id": str(membre.utilisateur_id),
            "recrutement_role": AgentRecrutementRole.RECRUTEUR.value,
        }

        response = authenticated_client.put(_url(organisme.id, recrutement.pk), payload)

        assert response.status_code == status.HTTP_403_FORBIDDEN

    @pytest.mark.parametrize(
        "build_ids",
        [
            _unknown_organisme_ids,
            _unknown_recrutement_ids,
            _recrutement_from_another_organisme_ids,
        ],
        ids=[
            "unknown_organisme",
            "unknown_recrutement",
            "recrutement_from_another_organisme",
        ],
    )
    def test_returns_404_for_organisme_or_recrutement(
        self, authenticated_client, test_user, build_ids
    ):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR, utilisateur=test_user
        )
        organisme_uuid, recrutement_uuid = build_ids(organisme)
        payload = {
            "agent_id": str(uuid4()),
            "recrutement_role": AgentRecrutementRole.RECRUTEUR.value,
        }

        response = authenticated_client.put(
            _url(organisme_uuid, recrutement_uuid), payload
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_returns_404_when_agent_to_update_is_not_attached_to_organisme(
        self, authenticated_client, test_user
    ):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR, utilisateur=test_user
        )
        bare_agent = AgentDjangoFactory()
        recrutement = RecrutementDjangoFactory(organisme=organisme)
        payload = {
            "agent_id": str(bare_agent.utilisateur_id),
            "recrutement_role": AgentRecrutementRole.RECRUTEUR.value,
        }

        response = authenticated_client.put(_url(organisme.id, recrutement.pk), payload)

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_returns_404_when_agent_is_not_member_of_recrutement(
        self, authenticated_client, test_user
    ):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR, utilisateur=test_user
        )
        membre = OrganismeAgentDjangoFactory(
            organisme=organisme, role=AgentOrganismeRole.AGENT.value
        ).agent
        recrutement = RecrutementDjangoFactory(organisme=organisme)
        payload = {
            "agent_id": str(membre.utilisateur_id),
            "recrutement_role": AgentRecrutementRole.RECRUTEUR.value,
        }

        response = authenticated_client.put(_url(organisme.id, recrutement.pk), payload)

        assert response.status_code == status.HTTP_404_NOT_FOUND


class TestResponsableOnAnotherResponsable:
    def test_cannot_demote_another_responsable(self, authenticated_client, test_user):
        organisme, recrutement, _ = _responsable_non_superviseur(test_user)
        autre = _membre(organisme, recrutement, AgentRecrutementRole.RESPONSABLE)

        response = authenticated_client.put(
            _url(organisme.id, recrutement.pk),
            _payload(autre, AgentRecrutementRole.RECRUTEUR),
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert _role_et_revocation(recrutement, autre) == (
            AgentRecrutementRole.RESPONSABLE.value,
            None,
        )
        assert not AuditLogModel.objects.exists()

    def test_cannot_revoke_another_responsable(self, authenticated_client, test_user):
        organisme, recrutement, _ = _responsable_non_superviseur(test_user)
        autre = _membre(organisme, recrutement, AgentRecrutementRole.RESPONSABLE)

        response = authenticated_client.put(
            _url(organisme.id, recrutement.pk),
            _revocation(autre, AgentRecrutementRole.RESPONSABLE),
            format="json",
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert _role_et_revocation(recrutement, autre) == (
            AgentRecrutementRole.RESPONSABLE.value,
            None,
        )
        assert not AuditLogModel.objects.exists()

    @pytest.mark.parametrize(
        "role", [AgentRecrutementRole.RECRUTEUR, AgentRecrutementRole.CONTRIBUTEUR]
    )
    def test_can_revoke_non_responsable(self, authenticated_client, test_user, role):
        organisme, recrutement, _ = _responsable_non_superviseur(test_user)
        membre = _membre(organisme, recrutement, role)

        response = authenticated_client.put(
            _url(organisme.id, recrutement.pk),
            _revocation(membre, role),
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK
        assert _role_et_revocation(recrutement, membre)[1] is not None

    def test_can_demote_itself(self, authenticated_client, test_user):
        organisme, recrutement, demandeur = _responsable_non_superviseur(test_user)

        response = authenticated_client.put(
            _url(organisme.id, recrutement.pk),
            _payload(demandeur, AgentRecrutementRole.RECRUTEUR),
        )

        assert response.status_code == status.HTTP_200_OK
        assert (
            _role_et_revocation(recrutement, demandeur)[0]
            == AgentRecrutementRole.RECRUTEUR.value
        )

    def test_can_revoke_itself(self, authenticated_client, test_user):
        organisme, recrutement, demandeur = _responsable_non_superviseur(test_user)

        response = authenticated_client.put(
            _url(organisme.id, recrutement.pk),
            _revocation(demandeur, AgentRecrutementRole.RESPONSABLE),
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK
        assert _role_et_revocation(recrutement, demandeur)[1] is not None


class TestSuperviseurAndStaffOnResponsable:
    def test_superviseur_can_demote_and_revoke_responsable(
        self, authenticated_client, test_user
    ):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR, utilisateur=test_user
        )
        recrutement = RecrutementDjangoFactory(organisme=organisme)
        demote = _membre(organisme, recrutement, AgentRecrutementRole.RESPONSABLE)
        retire = _membre(organisme, recrutement, AgentRecrutementRole.RESPONSABLE)

        demote_response = authenticated_client.put(
            _url(organisme.id, recrutement.pk),
            _payload(demote, AgentRecrutementRole.RECRUTEUR),
        )
        retire_response = authenticated_client.put(
            _url(organisme.id, recrutement.pk),
            _revocation(retire, AgentRecrutementRole.RESPONSABLE),
            format="json",
        )

        assert demote_response.status_code == status.HTTP_200_OK
        assert retire_response.status_code == status.HTTP_200_OK
        assert (
            _role_et_revocation(recrutement, demote)[0]
            == AgentRecrutementRole.RECRUTEUR.value
        )
        assert _role_et_revocation(recrutement, retire)[1] is not None

    def test_staff_can_demote_and_revoke_responsable(self, api_client):
        api_client.force_login(UtilisateurDjangoFactory(is_staff=True))
        organisme = OrganismeDjangoFactory()
        recrutement = RecrutementDjangoFactory(organisme=organisme)
        demote = _membre(organisme, recrutement, AgentRecrutementRole.RESPONSABLE)
        retire = _membre(organisme, recrutement, AgentRecrutementRole.RESPONSABLE)

        demote_response = api_client.put(
            _url(organisme.id, recrutement.pk),
            _payload(demote, AgentRecrutementRole.RECRUTEUR),
        )
        retire_response = api_client.put(
            _url(organisme.id, recrutement.pk),
            _revocation(retire, AgentRecrutementRole.RESPONSABLE),
            format="json",
        )

        assert demote_response.status_code == status.HTTP_200_OK
        assert retire_response.status_code == status.HTTP_200_OK


class TestAuthorizedActionsOnMembers:
    def test_responsable_gets_actions_except_on_another_responsable(
        self, authenticated_client, test_user
    ):
        organisme, recrutement, demandeur = _responsable_non_superviseur(test_user)
        autre = _membre(organisme, recrutement, AgentRecrutementRole.RESPONSABLE)
        recruteur = _membre(organisme, recrutement, AgentRecrutementRole.RECRUTEUR)

        response = authenticated_client.get(_url(organisme.id, recrutement.pk))

        assert response.status_code == status.HTTP_200_OK
        actions = {
            r["uuid"]: r["authorized_actions"] for r in response.json()["results"]
        }
        attendu = {
            str(demandeur.utilisateur_id): _ACTIONS_SUR_MEMBRE,
            str(autre.utilisateur_id): [],
            str(recruteur.utilisateur_id): _ACTIONS_SUR_MEMBRE,
        }
        assert {uuid: actions[uuid] for uuid in attendu} == attendu

    def test_superviseur_gets_actions_on_every_member(
        self, authenticated_client, test_user
    ):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR, utilisateur=test_user
        )
        recrutement = RecrutementDjangoFactory(organisme=organisme)
        _membre(organisme, recrutement, AgentRecrutementRole.RESPONSABLE)
        _membre(organisme, recrutement, AgentRecrutementRole.CONTRIBUTEUR)

        response = authenticated_client.get(_url(organisme.id, recrutement.pk))

        assert [r["authorized_actions"] for r in response.json()["results"]] == [
            _ACTIONS_SUR_MEMBRE
        ] * 3

    def test_staff_gets_actions_on_every_member(self, api_client):
        api_client.force_login(UtilisateurDjangoFactory(is_staff=True))
        organisme = OrganismeDjangoFactory()
        recrutement = RecrutementDjangoFactory(organisme=organisme)
        _membre(organisme, recrutement, AgentRecrutementRole.RESPONSABLE)

        response = api_client.get(_url(organisme.id, recrutement.pk))

        assert [r["authorized_actions"] for r in response.json()["results"]] == [
            _ACTIONS_SUR_MEMBRE
        ] * 2

    def test_query_count_does_not_grow_with_members_for_a_responsable(
        self, authenticated_client, test_user
    ):
        organisme, recrutement, _ = _responsable_non_superviseur(test_user)
        url = _url(organisme.id, recrutement.pk)
        with CaptureQueriesContext(connection) as avec_un_membre:
            authenticated_client.get(url)
        for _ in range(5):
            _membre(organisme, recrutement, AgentRecrutementRole.RESPONSABLE)

        with CaptureQueriesContext(connection) as avec_six_membres:
            response = authenticated_client.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert len(avec_six_membres) == len(avec_un_membre)
