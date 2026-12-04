from uuid import uuid4

import pytest
from django.urls import reverse
from rest_framework import status

from domain.recruteur.value_objects.roles import (
    AgentOrganismeRole,
    AgentRecrutementRole,
)
from infrastructure.factories.identite.agent_django_factory import (
    AgentDjangoFactory,
)
from infrastructure.factories.identite.organisme_django_factory import (
    OrganismeDjangoFactory,
    create_organisme_with_agent,
)
from infrastructure.factories.recruteur.recrutement_django_factory import (
    RecrutementAgentDjangoFactory,
    RecrutementDjangoFactory,
)

ABSENT = {"code": "not_found", "message": "Ressource introuvable."}


def _url(organisme_id) -> str:
    return reverse(
        "recruteur:organisme_parametres_agents_recherche",
        kwargs={"organisme_uuid": str(organisme_id)},
    )


def _agent_payload(agent) -> dict:
    return {
        "uuid": str(agent.utilisateur_id),
        "email": agent.utilisateur.email,
        "prenom": agent.utilisateur.first_name,
        "nom": agent.utilisateur.last_name,
        "intitule_poste": agent.intitule_poste,
    }


class TestAgentRechercheView:
    def test_anonymous_access_is_unauthorized(self, api_client):
        response = api_client.get(_url(uuid4()), {"email": "agent@example.com"})

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_unknown_email_returns_an_empty_list(self, authenticated_client, test_user):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR,
            utilisateur=test_user,
        )

        response = authenticated_client.get(
            _url(organisme.id), {"email": "inconnu@example.com"}
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.json() == []

    def test_known_email_returns_the_agent(self, authenticated_client, test_user):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR,
            utilisateur=test_user,
        )
        autre_agent = AgentDjangoFactory()

        response = authenticated_client.get(
            _url(organisme.id), {"email": autre_agent.utilisateur.email}
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.json() == [_agent_payload(autre_agent)]

    def test_agent_responsable_of_a_recrutement_is_allowed(
        self, authenticated_client, test_user
    ):
        agent, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.AGENT,
            utilisateur=test_user,
        )
        RecrutementAgentDjangoFactory(
            recrutement=RecrutementDjangoFactory(organisme=organisme),
            agent=agent,
            role=AgentRecrutementRole.RESPONSABLE.value,
        )
        autre_agent = AgentDjangoFactory()

        response = authenticated_client.get(
            _url(organisme.id), {"email": autre_agent.utilisateur.email}
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.json() == [_agent_payload(autre_agent)]

    def test_staff_without_role_is_allowed(self, authenticated_client, test_user):
        test_user.is_staff = True
        test_user.save()
        organisme = OrganismeDjangoFactory()
        autre_agent = AgentDjangoFactory()

        response = authenticated_client.get(
            _url(organisme.id), {"email": autre_agent.utilisateur.email}
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.json() == [_agent_payload(autre_agent)]

    @pytest.mark.parametrize(
        "cas", ["organisme-inconnu", "non-membre", "agent-non-responsable"]
    )
    def test_refusals_and_unknown_organisme_share_the_same_404(
        self, authenticated_client, test_user, cas
    ):
        if cas == "organisme-inconnu":
            organisme_id = uuid4()
        elif cas == "non-membre":
            organisme_id = OrganismeDjangoFactory().id
        else:
            _, organisme = create_organisme_with_agent(
                role=AgentOrganismeRole.AGENT,
                utilisateur=test_user,
            )
            organisme_id = organisme.id
        autre_agent = AgentDjangoFactory()

        response = authenticated_client.get(
            _url(organisme_id), {"email": autre_agent.utilisateur.email}
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == ABSENT

    @pytest.mark.parametrize("query", [{}, {"email": "not-an-email"}])
    def test_missing_or_invalid_email_returns_400(
        self, authenticated_client, test_user, query
    ):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR,
            utilisateur=test_user,
        )

        response = authenticated_client.get(_url(organisme.id), query)

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        body = response.json()
        assert body["code"] == "invalid"
        assert list(body["fields"]) == ["email"]
