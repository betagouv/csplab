from datetime import UTC, datetime
from uuid import uuid4

import pytest
from django.urls import reverse
from rest_framework import status

from domain.recruteur.value_objects.roles import (
    AgentOrganismeRole,
    AgentRecrutementRole,
)
from infrastructure.django_apps.commons.enums import AuditAction, ObjectType
from infrastructure.django_apps.commons.models import AuditLogModel
from infrastructure.django_apps.tag.models import RecrutementAgentTagModel, TagCategory
from infrastructure.factories.identite.organisme_django_factory import (
    OrganismeAgentDjangoFactory,
    create_organisme_with_agent,
)
from infrastructure.factories.recruteur.recrutement_django_factory import (
    RecrutementAgentDjangoFactory,
    RecrutementDjangoFactory,
)
from infrastructure.factories.tag.tag_django_factory import (
    RecrutementAgentTagDjangoFactory,
    TagDjangoFactory,
)

NOT_FOUND = {"code": "not_found", "message": "Ressource introuvable."}


def _member_tags_url(organisme_id, recrutement_id, agent_id) -> str:
    return reverse(
        "recruteur:recrutement_agent_tags",
        kwargs={
            "organisme_uuid": str(organisme_id),
            "recrutement_uuid": str(recrutement_id),
            "agent_uuid": str(agent_id),
        },
    )


def _member_tag_url(organisme_id, recrutement_id, agent_id, tag_id) -> str:
    return reverse(
        "recruteur:recrutement_agent_tag",
        kwargs={
            "organisme_uuid": str(organisme_id),
            "recrutement_uuid": str(recrutement_id),
            "agent_uuid": str(agent_id),
            "tag_uuid": str(tag_id),
        },
    )


def _equipe_url(organisme_id, recrutement_id) -> str:
    return reverse(
        "recruteur:organisme_recrutement_parametres_agents",
        kwargs={
            "organisme_uuid": str(organisme_id),
            "recrutement_uuid": str(recrutement_id),
        },
    )


def _member_events(recrutement_id, agent_id) -> list[str]:
    return list(
        AuditLogModel.objects.filter(
            object_type=ObjectType.RECRUTEMENT,
            object_id=recrutement_id,
            details__related_id=str(agent_id),
        ).values_list("action", flat=True)
    )


def _equipe(utilisateur, organisme_role, recrutement_role=None, **membre_kwargs):
    agent, organisme = create_organisme_with_agent(
        role=organisme_role, utilisateur=utilisateur
    )
    recrutement = RecrutementDjangoFactory(organisme=organisme)
    if recrutement_role is not None:
        RecrutementAgentDjangoFactory(
            recrutement=recrutement, agent=agent, role=recrutement_role.value
        )
    membre = RecrutementAgentDjangoFactory(recrutement=recrutement, **membre_kwargs)
    return organisme, recrutement, membre


def _member_tag(organisme):
    return TagDjangoFactory(organisme=organisme, category=TagCategory.RECRUTEMENT_AGENT)


ROLES_AUTORISES = pytest.mark.parametrize(
    ("organisme_role", "recrutement_role"),
    [
        (AgentOrganismeRole.SUPERVISEUR, None),
        (AgentOrganismeRole.AGENT, AgentRecrutementRole.RESPONSABLE),
    ],
    ids=["superviseur", "agent_responsable"],
)

ROLES_REFUSES = pytest.mark.parametrize(
    "recrutement_role",
    [AgentRecrutementRole.CONTRIBUTEUR, AgentRecrutementRole.RECRUTEUR],
    ids=["contributeur", "recruteur"],
)


class TestRecrutementAgentTagsView:
    def test_anonymous_access_is_unauthorized(self, api_client):
        url = _member_tags_url(uuid4(), uuid4(), uuid4())

        response = api_client.post(url, data={"tag_uuid": str(uuid4())}, format="json")

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    @ROLES_REFUSES
    def test_member_without_responsable_role_is_not_found(
        self, authenticated_client, test_user, recrutement_role
    ):
        organisme, recrutement, membre = _equipe(
            test_user, AgentOrganismeRole.AGENT, recrutement_role
        )
        tag = _member_tag(organisme)

        response = authenticated_client.post(
            _member_tags_url(organisme.id, recrutement.pk, membre.agent_id),
            data={"tag_uuid": str(tag.id)},
            format="json",
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == NOT_FOUND
        assert not RecrutementAgentTagModel.objects.exists()
        assert _member_events(recrutement.pk, membre.agent_id) == []

    def test_revoked_member_is_not_found(self, authenticated_client, test_user):
        organisme, recrutement, membre = _equipe(
            test_user,
            AgentOrganismeRole.SUPERVISEUR,
            date_revocation=datetime.now(UTC),
        )
        tag = _member_tag(organisme)

        response = authenticated_client.post(
            _member_tags_url(organisme.id, recrutement.pk, membre.agent_id),
            data={"tag_uuid": str(tag.id)},
            format="json",
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert not RecrutementAgentTagModel.objects.exists()
        assert _member_events(recrutement.pk, membre.agent_id) == []

    def test_tag_of_another_organisme_is_not_found(
        self, authenticated_client, test_user
    ):
        organisme, recrutement, membre = _equipe(
            test_user, AgentOrganismeRole.SUPERVISEUR
        )
        tag = TagDjangoFactory(category=TagCategory.RECRUTEMENT_AGENT)

        response = authenticated_client.post(
            _member_tags_url(organisme.id, recrutement.pk, membre.agent_id),
            data={"tag_uuid": str(tag.id)},
            format="json",
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert not RecrutementAgentTagModel.objects.exists()
        assert _member_events(recrutement.pk, membre.agent_id) == []

    def test_tag_of_another_category_is_rejected(self, authenticated_client, test_user):
        organisme, recrutement, membre = _equipe(
            test_user, AgentOrganismeRole.SUPERVISEUR
        )
        tag = TagDjangoFactory(organisme=organisme, category=TagCategory.CANDIDATURE)

        response = authenticated_client.post(
            _member_tags_url(organisme.id, recrutement.pk, membre.agent_id),
            data={"tag_uuid": str(tag.id)},
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert list(response.json()["fields"]) == ["tag_uuid"]
        assert not RecrutementAgentTagModel.objects.exists()
        assert _member_events(recrutement.pk, membre.agent_id) == []

    def test_member_already_tagged_is_a_conflict(self, authenticated_client, test_user):
        organisme, recrutement, membre = _equipe(
            test_user, AgentOrganismeRole.SUPERVISEUR
        )
        pose = RecrutementAgentTagDjangoFactory(recrutement_agent=membre)

        response = authenticated_client.post(
            _member_tags_url(organisme.id, recrutement.pk, membre.agent_id),
            data={"tag_uuid": str(_member_tag(organisme).id)},
            format="json",
        )

        assert response.status_code == status.HTTP_409_CONFLICT
        assert response.json()["code"] == "agent_already_tagged"
        assert list(
            RecrutementAgentTagModel.objects.filter(
                recrutement_agent=membre
            ).values_list("pk", flat=True)
        ) == [pose.pk]
        assert _member_events(recrutement.pk, membre.agent_id) == []

    @ROLES_AUTORISES
    def test_tags_the_member(
        self, authenticated_client, test_user, organisme_role, recrutement_role
    ):
        organisme, recrutement, membre = _equipe(
            test_user, organisme_role, recrutement_role
        )
        tag = _member_tag(organisme)

        response = authenticated_client.post(
            _member_tags_url(organisme.id, recrutement.pk, membre.agent_id),
            data={"tag_uuid": str(tag.id)},
            format="json",
        )

        assert response.status_code == status.HTTP_201_CREATED
        assert response.content == b""
        assert list(
            RecrutementAgentTagModel.objects.filter(
                recrutement_agent=membre
            ).values_list("tag_id", flat=True)
        ) == [tag.id]
        assert _member_events(recrutement.pk, membre.agent_id) == [
            AuditAction.RECRUTEMENT_AGENT_TAG_ATTACHED
        ]
        assert AuditLogModel.objects.get(
            action=AuditAction.RECRUTEMENT_AGENT_TAG_ATTACHED
        ).details == {
            "type": "tag",
            "id": str(tag.id),
            "name": tag.name,
            "related_type": "agent",
            "related_id": str(membre.agent_id),
        }


class TestRecrutementAgentTagDetailView:
    def test_anonymous_access_is_unauthorized(self, api_client):
        url = _member_tag_url(uuid4(), uuid4(), uuid4(), uuid4())

        response = api_client.delete(url, format="json")

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    @ROLES_REFUSES
    def test_member_without_responsable_role_is_not_found(
        self, authenticated_client, test_user, recrutement_role
    ):
        organisme, recrutement, membre = _equipe(
            test_user, AgentOrganismeRole.AGENT, recrutement_role
        )
        pose = RecrutementAgentTagDjangoFactory(recrutement_agent=membre)

        response = authenticated_client.delete(
            _member_tag_url(organisme.id, recrutement.pk, membre.agent_id, pose.tag_id),
            format="json",
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == NOT_FOUND
        assert RecrutementAgentTagModel.objects.filter(pk=pose.pk).exists()
        assert _member_events(recrutement.pk, membre.agent_id) == []

    def test_revoked_member_is_not_found(self, authenticated_client, test_user):
        organisme, recrutement, membre = _equipe(
            test_user,
            AgentOrganismeRole.SUPERVISEUR,
            date_revocation=datetime.now(UTC),
        )
        pose = RecrutementAgentTagDjangoFactory(recrutement_agent=membre)

        response = authenticated_client.delete(
            _member_tag_url(organisme.id, recrutement.pk, membre.agent_id, pose.tag_id),
            format="json",
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert RecrutementAgentTagModel.objects.filter(pk=pose.pk).exists()
        assert _member_events(recrutement.pk, membre.agent_id) == []

    def test_tag_not_on_member_is_not_found(self, authenticated_client, test_user):
        organisme, recrutement, membre = _equipe(
            test_user, AgentOrganismeRole.SUPERVISEUR
        )
        pose = RecrutementAgentTagDjangoFactory(recrutement_agent=membre)
        autre = _member_tag(organisme)

        response = authenticated_client.delete(
            _member_tag_url(organisme.id, recrutement.pk, membre.agent_id, autre.id),
            format="json",
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == NOT_FOUND
        assert RecrutementAgentTagModel.objects.filter(pk=pose.pk).exists()
        assert _member_events(recrutement.pk, membre.agent_id) == []

    @ROLES_AUTORISES
    def test_removes_only_this_member_tag(
        self, authenticated_client, test_user, organisme_role, recrutement_role
    ):
        organisme, recrutement, membre = _equipe(
            test_user, organisme_role, recrutement_role
        )
        pose = RecrutementAgentTagDjangoFactory(recrutement_agent=membre)
        autre_membre_pose = RecrutementAgentTagDjangoFactory(
            recrutement_agent__recrutement=recrutement, tag=pose.tag
        )

        response = authenticated_client.delete(
            _member_tag_url(organisme.id, recrutement.pk, membre.agent_id, pose.tag_id),
            format="json",
        )

        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert list(RecrutementAgentTagModel.objects.values_list("pk", flat=True)) == [
            autre_membre_pose.pk
        ]
        assert _member_events(recrutement.pk, membre.agent_id) == [
            AuditAction.RECRUTEMENT_AGENT_TAG_DETACHED
        ]
        assert AuditLogModel.objects.get(
            action=AuditAction.RECRUTEMENT_AGENT_TAG_DETACHED
        ).details == {
            "type": "tag",
            "id": str(pose.tag_id),
            "name": pose.tag.name,
            "related_type": "agent",
            "related_id": str(membre.agent_id),
        }


class TestReinstatedMemberTag:
    def test_reinstated_member_gets_its_tag_back(self, authenticated_client, test_user):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR, utilisateur=test_user
        )
        agent = OrganismeAgentDjangoFactory(
            organisme=organisme, role=AgentOrganismeRole.AGENT.value
        ).agent
        recrutement = RecrutementDjangoFactory(organisme=organisme)
        membre = RecrutementAgentDjangoFactory(
            recrutement=recrutement,
            agent=agent,
            role=AgentRecrutementRole.CONTRIBUTEUR.value,
        )
        pose = RecrutementAgentTagDjangoFactory(
            recrutement_agent=membre, tag=_member_tag(organisme)
        )
        url = _equipe_url(organisme.id, recrutement.pk)
        agent_id = str(agent.utilisateur_id)

        retrait = authenticated_client.put(
            url,
            {
                "agent_id": agent_id,
                "recrutement_role": AgentRecrutementRole.CONTRIBUTEUR.value,
                "date_revocation_recrutement": datetime.now(UTC),
            },
            format="json",
        )
        reintegration = authenticated_client.post(
            url,
            {
                "agent_id": agent_id,
                "recrutement_role": AgentRecrutementRole.RECRUTEUR.value,
            },
            format="json",
        )
        equipe = authenticated_client.get(url).json()["results"]

        assert retrait.status_code == status.HTTP_200_OK
        assert reintegration.status_code == status.HTTP_201_CREATED
        assert [
            (m["recrutement_role"], [tag["uuid"] for tag in m["tags"]])
            for m in equipe
            if m["uuid"] == agent_id
        ] == [(AgentRecrutementRole.RECRUTEUR.value, [str(pose.tag_id)])]
