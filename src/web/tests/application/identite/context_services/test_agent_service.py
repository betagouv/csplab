from unittest.mock import Mock, patch

import pytest

from application.identite.context_services.agent_service import get_or_create_agent
from domain.identite.errors.organisme_permission_errors import AccesOrganismeRefuse
from domain.recruteur.value_objects.roles import AgentOrganismeRole
from infrastructure.django_apps.commons.enums import AuditAction, ObjectType
from infrastructure.django_apps.commons.models import AuditLogModel
from infrastructure.django_apps.users.models import ProfilAgentModel, UserModel
from infrastructure.factories.identite.agent_django_factory import AgentDjangoFactory
from infrastructure.factories.identite.candidat_django_factory import (
    CandidatDjangoFactory,
)
from infrastructure.factories.identite.organisme_django_factory import (
    OrganismeDjangoFactory,
    create_organisme_with_agent,
)
from infrastructure.factories.identite.utilisateur_django_factory import (
    UtilisateurDjangoFactory,
)

EMAIL = "marie.martin@example.com"
EMAIL_IN_ANOTHER_CASE = "Marie.MARTIN@example.com"


@pytest.fixture(name="superviseur_and_organisme")
def superviseur_and_organisme_fixture(db):
    agent, organisme = create_organisme_with_agent(role=AgentOrganismeRole.SUPERVISEUR)
    return agent.utilisateur, organisme


def test_creates_an_account_without_usable_password_and_logs_the_caller(
    superviseur_and_organisme,
):
    superviseur, organisme = superviseur_and_organisme

    agent = get_or_create_agent(
        email=EMAIL_IN_ANOTHER_CASE, organisme_id=organisme.id, user=superviseur
    )

    created = UserModel.objects.get(email=EMAIL)
    assert agent.utilisateur == created
    assert not created.has_usable_password()
    [log] = AuditLogModel.objects.all()
    assert (log.action, log.actor_id, log.object_type, log.object_id) == (
        AuditAction.AGENT_PROFILE_CREATED,
        superviseur.username,
        ObjectType.USER,
        created.username,
    )


def test_returns_the_existing_agent_whatever_the_case(superviseur_and_organisme):
    superviseur, organisme = superviseur_and_organisme
    existing = AgentDjangoFactory(utilisateur__email=EMAIL)

    agent = get_or_create_agent(
        email=EMAIL_IN_ANOTHER_CASE, organisme_id=organisme.id, user=superviseur
    )

    assert agent == existing
    assert not AuditLogModel.objects.exists()


def test_adds_the_agent_profile_to_an_existing_candidat_account(
    superviseur_and_organisme,
):
    superviseur, organisme = superviseur_and_organisme
    candidat = CandidatDjangoFactory(utilisateur__email=EMAIL)

    agent = get_or_create_agent(
        email=EMAIL_IN_ANOTHER_CASE, organisme_id=organisme.id, user=superviseur
    )

    assert agent.utilisateur == candidat.utilisateur
    assert AuditLogModel.objects.get().object_id == candidat.utilisateur_id


def test_creates_nothing_for_a_caller_outside_the_organisme(db):
    with pytest.raises(AccesOrganismeRefuse):
        get_or_create_agent(
            email=EMAIL,
            organisme_id=OrganismeDjangoFactory().id,
            user=UtilisateurDjangoFactory(),
        )

    assert not UserModel.objects.filter(email=EMAIL).exists()


@patch.object(
    AuditLogModel, "save", new=Mock(side_effect=RuntimeError("audit log write failed"))
)
def test_rolls_back_account_and_profile_when_the_audit_log_fails(
    superviseur_and_organisme,
):
    superviseur, organisme = superviseur_and_organisme

    with pytest.raises(RuntimeError):
        get_or_create_agent(email=EMAIL, organisme_id=organisme.id, user=superviseur)

    assert not UserModel.objects.filter(email=EMAIL).exists()
    assert not ProfilAgentModel.objects.filter(utilisateur__email=EMAIL).exists()
