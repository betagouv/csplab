from uuid import uuid4

import pytest
from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.utils import timezone

from application.recruteur.services.update_recrutement_agent import (
    update_recrutement_agent,
)
from domain.commons.errors.organisme_errors import OrganismeNexistePas
from domain.identite.errors.organisme_permission_errors import (
    AccesOrganismeRefuse,
    AccesRecrutementRefuse,
)
from domain.recruteur.errors.organisme_agent_errors import AgentNonRattache
from domain.recruteur.errors.recrutement_agent_errors import AgentNonMembreRecrutement
from domain.recruteur.errors.recrutement_errors import RecrutementInexistant
from domain.recruteur.value_objects.roles import (
    AgentOrganismeRole,
    AgentRecrutementRole,
)
from infrastructure.django_apps.commons.enums import ObjectType
from infrastructure.django_apps.commons.models import AuditLogModel
from infrastructure.django_apps.recruteur.models.recrutement import (
    RecrutementAgentModel,
)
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


def test_responsable_updates_agent_role(db):
    responsable, organisme = create_organisme_with_agent(
        role=AgentOrganismeRole.SUPERVISEUR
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

    recrutement_agent = update_recrutement_agent(
        organisme_id=organisme.id,
        recrutement_id=recrutement.pk,
        agent_id=membre.utilisateur_id,
        role=AgentRecrutementRole.RECRUTEUR.value,
        utilisateur=responsable.utilisateur,
    )

    assert recrutement_agent.role == AgentRecrutementRole.RECRUTEUR.value
    assert (
        RecrutementAgentModel.objects.get(
            recrutement_id=recrutement.pk, agent_id=membre.utilisateur_id
        ).role
        == AgentRecrutementRole.RECRUTEUR.value
    )

    logs = list(
        AuditLogModel.objects.filter(
            object_type=ObjectType.RECRUTEMENT,
            details__id=str(membre.utilisateur_id),
        )
    )
    assert len(logs) == 1
    assert logs[0].action == "AgentRecrutementRoleModifie"
    assert logs[0].details == {
        "type": "agent",
        "id": str(membre.utilisateur_id),
        "role": AgentRecrutementRole.RECRUTEUR.value,
    }
    assert logs[0].actor_id == responsable.utilisateur_id


def test_staff_bypasses_role_check(db):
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

    recrutement_agent = update_recrutement_agent(
        organisme_id=organisme.id,
        recrutement_id=recrutement.pk,
        agent_id=membre.utilisateur_id,
        role=AgentRecrutementRole.RECRUTEUR.value,
        utilisateur=UtilisateurDjangoFactory(is_staff=True),
    )

    assert recrutement_agent.role == AgentRecrutementRole.RECRUTEUR.value


def test_denied_when_demandeur_responsable_role_is_revoked(db):
    demandeur, organisme = create_organisme_with_agent(role=AgentOrganismeRole.AGENT)
    membre = OrganismeAgentDjangoFactory(
        organisme=organisme, role=AgentOrganismeRole.AGENT.value
    ).agent
    recrutement = RecrutementDjangoFactory(organisme=organisme)
    RecrutementAgentDjangoFactory(
        recrutement=recrutement,
        agent=demandeur,
        role=AgentRecrutementRole.RESPONSABLE.value,
        date_revocation=timezone.now(),
    )
    RecrutementAgentDjangoFactory(
        recrutement=recrutement,
        agent=membre,
        role=AgentRecrutementRole.CONTRIBUTEUR.value,
    )

    with pytest.raises(AccesRecrutementRefuse):
        update_recrutement_agent(
            organisme_id=organisme.id,
            recrutement_id=recrutement.pk,
            agent_id=membre.utilisateur_id,
            role=AgentRecrutementRole.RECRUTEUR.value,
            utilisateur=demandeur.utilisateur,
        )

    assert (
        RecrutementAgentModel.objects.get(
            recrutement_id=recrutement.pk, agent_id=membre.utilisateur_id
        ).role
        == AgentRecrutementRole.CONTRIBUTEUR.value
    )


@pytest.mark.parametrize(
    "role", [AgentOrganismeRole.AGENT, None], ids=["membre_role", "no_organisme_role"]
)
def test_denied_when_demandeur_is_not_responsable(db, role):
    if role is None:
        organisme = OrganismeDjangoFactory()
        utilisateur = UtilisateurDjangoFactory()
    else:
        demandeur, organisme = create_organisme_with_agent(role=role)
        utilisateur = demandeur.utilisateur
    membre = OrganismeAgentDjangoFactory(
        organisme=organisme, role=AgentOrganismeRole.AGENT.value
    ).agent
    recrutement = RecrutementDjangoFactory(organisme=organisme)
    RecrutementAgentDjangoFactory(
        recrutement=recrutement,
        agent=membre,
        role=AgentRecrutementRole.CONTRIBUTEUR.value,
    )

    with pytest.raises((AccesOrganismeRefuse, AccesRecrutementRefuse)):
        update_recrutement_agent(
            organisme_id=organisme.id,
            recrutement_id=recrutement.pk,
            agent_id=membre.utilisateur_id,
            role=AgentRecrutementRole.RECRUTEUR.value,
            utilisateur=utilisateur,
        )

    assert (
        RecrutementAgentModel.objects.get(
            recrutement_id=recrutement.pk, agent_id=membre.utilisateur_id
        ).role
        == AgentRecrutementRole.CONTRIBUTEUR.value
    )
    assert (
        list(
            AuditLogModel.objects.filter(
                object_type=ObjectType.RECRUTEMENT,
                details__id=str(membre.utilisateur_id),
            )
        )
        == []
    )


def test_raises_when_organisme_does_not_exist(db):
    membre = AgentDjangoFactory()

    with pytest.raises(OrganismeNexistePas):
        update_recrutement_agent(
            organisme_id=uuid4(),
            recrutement_id=uuid4(),
            agent_id=membre.utilisateur_id,
            role=AgentRecrutementRole.CONTRIBUTEUR.value,
            utilisateur=UtilisateurDjangoFactory(),
        )


def test_raises_when_recrutement_does_not_belong_to_organisme(db):
    responsable, organisme = create_organisme_with_agent(
        role=AgentOrganismeRole.SUPERVISEUR
    )
    membre = OrganismeAgentDjangoFactory(
        organisme=organisme, role=AgentOrganismeRole.AGENT.value
    ).agent
    autre_organisme = OrganismeDjangoFactory()
    recrutement = RecrutementDjangoFactory(organisme=autre_organisme)

    with pytest.raises(RecrutementInexistant):
        update_recrutement_agent(
            organisme_id=organisme.id,
            recrutement_id=recrutement.pk,
            agent_id=membre.utilisateur_id,
            role=AgentRecrutementRole.CONTRIBUTEUR.value,
            utilisateur=responsable.utilisateur,
        )


def test_raises_when_agent_to_update_is_not_attached_to_organisme(db):
    responsable, organisme = create_organisme_with_agent(
        role=AgentOrganismeRole.SUPERVISEUR
    )
    bare_agent = AgentDjangoFactory()
    recrutement = RecrutementDjangoFactory(organisme=organisme)

    with pytest.raises(AgentNonRattache):
        update_recrutement_agent(
            organisme_id=organisme.id,
            recrutement_id=recrutement.pk,
            agent_id=bare_agent.utilisateur_id,
            role=AgentRecrutementRole.CONTRIBUTEUR.value,
            utilisateur=responsable.utilisateur,
        )


def test_raises_when_agent_is_not_member_of_recrutement(db):
    responsable, organisme = create_organisme_with_agent(
        role=AgentOrganismeRole.SUPERVISEUR
    )
    membre = OrganismeAgentDjangoFactory(
        organisme=organisme, role=AgentOrganismeRole.AGENT.value
    ).agent
    recrutement = RecrutementDjangoFactory(organisme=organisme)

    with pytest.raises(AgentNonMembreRecrutement):
        update_recrutement_agent(
            organisme_id=organisme.id,
            recrutement_id=recrutement.pk,
            agent_id=membre.utilisateur_id,
            role=AgentRecrutementRole.CONTRIBUTEUR.value,
            utilisateur=responsable.utilisateur,
        )


def test_raises_when_agent_is_revoked_from_recrutement(db):
    responsable, organisme = create_organisme_with_agent(
        role=AgentOrganismeRole.SUPERVISEUR
    )
    membre = OrganismeAgentDjangoFactory(
        organisme=organisme, role=AgentOrganismeRole.AGENT.value
    ).agent
    recrutement = RecrutementDjangoFactory(organisme=organisme)
    RecrutementAgentDjangoFactory(
        recrutement=recrutement,
        agent=membre,
        role=AgentRecrutementRole.CONTRIBUTEUR.value,
        date_revocation=timezone.now(),
    )

    with pytest.raises(AgentNonMembreRecrutement):
        update_recrutement_agent(
            organisme_id=organisme.id,
            recrutement_id=recrutement.pk,
            agent_id=membre.utilisateur_id,
            role=AgentRecrutementRole.RECRUTEUR.value,
            utilisateur=responsable.utilisateur,
        )


def test_rolls_back_role_update_when_audit_log_write_fails(db, monkeypatch):
    responsable, organisme = create_organisme_with_agent(
        role=AgentOrganismeRole.SUPERVISEUR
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

    def _raise(*args, **kwargs):
        raise RuntimeError("audit log write failed")

    monkeypatch.setattr(AuditLogModel.objects, "create", _raise)

    with pytest.raises(RuntimeError):
        update_recrutement_agent(
            organisme_id=organisme.id,
            recrutement_id=recrutement.pk,
            agent_id=membre.utilisateur_id,
            role=AgentRecrutementRole.RECRUTEUR.value,
            utilisateur=responsable.utilisateur,
        )

    assert (
        RecrutementAgentModel.objects.get(
            recrutement_id=recrutement.pk, agent_id=membre.utilisateur_id
        ).role
        == AgentRecrutementRole.CONTRIBUTEUR.value
    )


def test_locks_the_member_before_checking_it(db):
    responsable, organisme = create_organisme_with_agent(
        role=AgentOrganismeRole.SUPERVISEUR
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

    with CaptureQueriesContext(connection) as requetes:
        update_recrutement_agent(
            organisme_id=organisme.id,
            recrutement_id=recrutement.pk,
            agent_id=membre.utilisateur_id,
            role=AgentRecrutementRole.RECRUTEUR.value,
            utilisateur=responsable.utilisateur,
        )

    verrous = [
        requete["sql"][requete["sql"].index(" FOR ") :]
        for requete in requetes.captured_queries
        if " FOR " in requete["sql"]
    ]
    assert verrous == [" FOR UPDATE"]
