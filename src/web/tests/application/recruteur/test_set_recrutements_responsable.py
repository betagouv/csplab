from unittest.mock import Mock, patch
from uuid import uuid4

import pytest
from django.utils import timezone

from application.recruteur.services.set_recrutements_responsable import (
    set_recrutements_responsable,
)
from domain.commons.errors.organisme_errors import OrganismeNexistePas
from domain.identite.errors.organisme_permission_errors import AccesOrganismeRefuse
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
from infrastructure.django_apps.users.models import UserModel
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

NEW_AGENT_EMAIL = "marie.martin@example.com"


def test_returns_reussite_for_each_recrutement_belonging_to_organisme(db):
    responsable, organisme = create_organisme_with_agent(
        role=AgentOrganismeRole.SUPERVISEUR
    )
    membre = OrganismeAgentDjangoFactory(
        organisme=organisme, role=AgentOrganismeRole.AGENT.value
    ).agent
    recrutements = [RecrutementDjangoFactory(organisme=organisme) for _ in range(3)]

    resultats = set_recrutements_responsable(
        organisme_id=organisme.id,
        recrutement_ids=[r.pk for r in recrutements],
        email=membre.utilisateur.email,
        utilisateur=responsable.utilisateur,
    )

    assert resultats["reussites"] == [r.pk for r in recrutements]
    assert resultats["echecs"] == []
    for recrutement in recrutements:
        recrutement_agent = RecrutementAgentModel.objects.get(
            recrutement_id=recrutement.pk, agent_id=membre.utilisateur_id
        )
        assert recrutement_agent.role == AgentRecrutementRole.RESPONSABLE.value
        assert recrutement_agent.date_revocation is None
        logs = list(
            AuditLogModel.objects.filter(
                object_type=ObjectType.RECRUTEMENT, object_id=recrutement.pk
            )
        )
        assert len(logs) == 1
        assert logs[0].action == "AgentRecrutementAjoute"
        assert logs[0].actor_id == responsable.utilisateur_id
        assert logs[0].details == {
            "type": "agent",
            "id": str(membre.utilisateur_id),
            "role": AgentRecrutementRole.RESPONSABLE.value,
        }


@patch.object(AuditLogModel, "save", new=Mock(side_effect=RuntimeError("audit failed")))
def test_rolls_back_every_write_when_the_audit_log_fails(db):
    responsable, organisme = create_organisme_with_agent(
        role=AgentOrganismeRole.SUPERVISEUR
    )
    membre = OrganismeAgentDjangoFactory(
        organisme=organisme, role=AgentOrganismeRole.AGENT.value
    ).agent
    recrutement = RecrutementDjangoFactory(organisme=organisme)

    with pytest.raises(RuntimeError):
        set_recrutements_responsable(
            organisme_id=organisme.id,
            recrutement_ids=[recrutement.pk],
            email=membre.utilisateur.email,
            utilisateur=responsable.utilisateur,
        )

    assert not RecrutementAgentModel.objects.filter(
        recrutement_id=recrutement.pk, agent_id=membre.utilisateur_id
    ).exists()


def test_staff_bypasses_role_check(db):
    organisme = OrganismeDjangoFactory()
    membre = OrganismeAgentDjangoFactory(
        organisme=organisme, role=AgentOrganismeRole.AGENT.value
    ).agent
    recrutement = RecrutementDjangoFactory(organisme=organisme)

    resultats = set_recrutements_responsable(
        organisme_id=organisme.id,
        recrutement_ids=[recrutement.pk],
        email=membre.utilisateur.email,
        utilisateur=UtilisateurDjangoFactory(is_staff=True),
    )

    assert resultats["reussites"] == [recrutement.pk]


@pytest.mark.parametrize(
    "role", [AgentOrganismeRole.AGENT, None], ids=["membre_role", "no_organisme_role"]
)
def test_denied_when_demandeur_is_not_superviseur(db, role):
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

    with pytest.raises(AccesOrganismeRefuse):
        set_recrutements_responsable(
            organisme_id=organisme.id,
            recrutement_ids=[recrutement.pk],
            email=membre.utilisateur.email,
            utilisateur=utilisateur,
        )


def test_denied_for_superviseur_of_another_organisme(db):
    _, organisme = create_organisme_with_agent(role=AgentOrganismeRole.SUPERVISEUR)
    autre_superviseur, _ = create_organisme_with_agent(
        role=AgentOrganismeRole.SUPERVISEUR
    )
    membre = OrganismeAgentDjangoFactory(
        organisme=organisme, role=AgentOrganismeRole.AGENT.value
    ).agent
    recrutement = RecrutementDjangoFactory(organisme=organisme)

    with pytest.raises(AccesOrganismeRefuse):
        set_recrutements_responsable(
            organisme_id=organisme.id,
            recrutement_ids=[recrutement.pk],
            email=membre.utilisateur.email,
            utilisateur=autre_superviseur.utilisateur,
        )


def test_raises_when_organisme_does_not_exist(db):
    membre = AgentDjangoFactory()

    with pytest.raises(OrganismeNexistePas):
        set_recrutements_responsable(
            organisme_id=uuid4(),
            recrutement_ids=[uuid4()],
            email=membre.utilisateur.email,
            utilisateur=UtilisateurDjangoFactory(),
        )


def test_writes_nothing_when_no_recrutement_belongs_to_the_organisme(db):
    superviseur, organisme = create_organisme_with_agent(
        role=AgentOrganismeRole.SUPERVISEUR
    )
    recrutement = RecrutementDjangoFactory(organisme=OrganismeDjangoFactory())

    resultats = set_recrutements_responsable(
        organisme_id=organisme.id,
        recrutement_ids=[recrutement.pk],
        email=NEW_AGENT_EMAIL,
        utilisateur=superviseur.utilisateur,
    )

    assert resultats["reussites"] == []
    assert [echec["recrutement_id"] for echec in resultats["echecs"]] == [
        recrutement.pk
    ]
    assert not UserModel.objects.filter(email=NEW_AGENT_EMAIL).exists()
    assert not AuditLogModel.objects.exists()


@patch.object(
    AuditLogModel,
    "save",
    new=Mock(side_effect=[None, None, RuntimeError("audit failed")]),
)
def test_rolls_back_the_new_account_when_the_recrutement_audit_log_fails(db):
    superviseur, organisme = create_organisme_with_agent(
        role=AgentOrganismeRole.SUPERVISEUR
    )
    recrutement = RecrutementDjangoFactory(organisme=organisme)

    with pytest.raises(RuntimeError):
        set_recrutements_responsable(
            organisme_id=organisme.id,
            recrutement_ids=[recrutement.pk],
            email=NEW_AGENT_EMAIL,
            utilisateur=superviseur.utilisateur,
        )

    assert not UserModel.objects.filter(email=NEW_AGENT_EMAIL).exists()


def test_does_not_raise_when_agent_has_profile_but_is_not_attached_to_organisme(db):
    responsable, organisme = create_organisme_with_agent(
        role=AgentOrganismeRole.SUPERVISEUR
    )
    bare_agent = AgentDjangoFactory()
    recrutement = RecrutementDjangoFactory(organisme=organisme)

    resultats = set_recrutements_responsable(
        organisme_id=organisme.id,
        recrutement_ids=[recrutement.pk],
        email=bare_agent.utilisateur.email,
        utilisateur=responsable.utilisateur,
    )

    assert resultats["reussites"] == [recrutement.pk]
    organisme_agent = OrganismeAgentModel.objects.get(
        organisme_id=organisme.id, agent_id=bare_agent.utilisateur_id
    )
    assert organisme_agent.role == AgentOrganismeRole.AGENT.value
    assert organisme_agent.date_revocation is None


def test_reattaches_agent_previously_revoked_from_organisme(db):
    responsable, organisme = create_organisme_with_agent(
        role=AgentOrganismeRole.SUPERVISEUR
    )
    membre = OrganismeAgentDjangoFactory(
        organisme=organisme,
        role=AgentOrganismeRole.SUPERVISEUR.value,
        date_revocation=timezone.now(),
    ).agent
    recrutement = RecrutementDjangoFactory(organisme=organisme)

    resultats = set_recrutements_responsable(
        organisme_id=organisme.id,
        recrutement_ids=[recrutement.pk],
        email=membre.utilisateur.email,
        utilisateur=responsable.utilisateur,
    )

    assert resultats["reussites"] == [recrutement.pk]
    organisme_agent = OrganismeAgentModel.objects.get(
        organisme_id=organisme.id, agent_id=membre.utilisateur_id
    )
    assert organisme_agent.role == AgentOrganismeRole.AGENT.value
    assert organisme_agent.date_revocation is None


def test_upgrades_existing_membership_to_responsable(db):
    responsable, organisme = create_organisme_with_agent(
        role=AgentOrganismeRole.SUPERVISEUR
    )
    membre = OrganismeAgentDjangoFactory(
        organisme=organisme, role=AgentOrganismeRole.AGENT.value
    ).agent
    recrutement = RecrutementDjangoFactory(organisme=organisme)
    existant = RecrutementAgentDjangoFactory(
        recrutement=recrutement,
        agent=membre,
        role=AgentRecrutementRole.CONTRIBUTEUR.value,
    )

    resultats = set_recrutements_responsable(
        organisme_id=organisme.id,
        recrutement_ids=[recrutement.pk],
        email=membre.utilisateur.email,
        utilisateur=responsable.utilisateur,
    )

    assert resultats["reussites"] == [recrutement.pk]
    recrutement_agent = RecrutementAgentModel.objects.get(
        recrutement_id=recrutement.pk, agent_id=membre.utilisateur_id
    )
    assert recrutement_agent.id == existant.id
    assert recrutement_agent.role == AgentRecrutementRole.RESPONSABLE.value
    logs = list(
        AuditLogModel.objects.filter(
            object_type=ObjectType.RECRUTEMENT, object_id=recrutement.pk
        )
    )
    assert len(logs) == 1
    assert logs[0].action == "AgentRecrutementModifie"


def test_reintegrates_agent_previously_revoked_from_recrutement(db):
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

    resultats = set_recrutements_responsable(
        organisme_id=organisme.id,
        recrutement_ids=[recrutement.pk],
        email=membre.utilisateur.email,
        utilisateur=responsable.utilisateur,
    )

    assert resultats["reussites"] == [recrutement.pk]
    recrutement_agent = RecrutementAgentModel.objects.get(
        recrutement_id=recrutement.pk, agent_id=membre.utilisateur_id
    )
    assert recrutement_agent.role == AgentRecrutementRole.RESPONSABLE.value
    assert recrutement_agent.date_revocation is None


def test_allows_multiple_responsables_on_same_recrutement(db):
    responsable, organisme = create_organisme_with_agent(
        role=AgentOrganismeRole.SUPERVISEUR
    )
    membre = OrganismeAgentDjangoFactory(
        organisme=organisme, role=AgentOrganismeRole.AGENT.value
    ).agent
    recrutement = RecrutementDjangoFactory(organisme=organisme)
    autre_membre = OrganismeAgentDjangoFactory(
        organisme=organisme, role=AgentOrganismeRole.AGENT.value
    ).agent
    RecrutementAgentDjangoFactory(
        recrutement=recrutement,
        agent=autre_membre,
        role=AgentRecrutementRole.RESPONSABLE.value,
    )

    resultats = set_recrutements_responsable(
        organisme_id=organisme.id,
        recrutement_ids=[recrutement.pk],
        email=membre.utilisateur.email,
        utilisateur=responsable.utilisateur,
    )

    assert resultats["reussites"] == [recrutement.pk]
    assert (
        RecrutementAgentModel.objects.get(
            recrutement_id=recrutement.pk, agent_id=membre.utilisateur_id
        ).role
        == AgentRecrutementRole.RESPONSABLE.value
    )
    assert (
        RecrutementAgentModel.objects.get(
            recrutement_id=recrutement.pk, agent_id=autre_membre.utilisateur_id
        ).role
        == AgentRecrutementRole.RESPONSABLE.value
    )


@pytest.mark.parametrize(
    "position", ["first", "last"], ids=["invalid_first", "invalid_last"]
)
def test_reports_echec_for_recrutement_belonging_to_another_organisme(db, position):
    responsable, organisme = create_organisme_with_agent(
        role=AgentOrganismeRole.SUPERVISEUR
    )
    membre = OrganismeAgentDjangoFactory(
        organisme=organisme, role=AgentOrganismeRole.AGENT.value
    ).agent
    valide = RecrutementDjangoFactory(organisme=organisme)
    autre_organisme = OrganismeDjangoFactory()
    invalide = RecrutementDjangoFactory(organisme=autre_organisme)
    ids = [invalide.pk, valide.pk] if position == "first" else [valide.pk, invalide.pk]

    resultats = set_recrutements_responsable(
        organisme_id=organisme.id,
        recrutement_ids=ids,
        email=membre.utilisateur.email,
        utilisateur=responsable.utilisateur,
    )

    assert resultats["reussites"] == [valide.pk]
    assert [echec["recrutement_id"] for echec in resultats["echecs"]] == [invalide.pk]
    assert resultats["echecs"][0]["raison"]
    assert not RecrutementAgentModel.objects.filter(
        recrutement_id=invalide.pk, agent_id=membre.utilisateur_id
    ).exists()
    assert (
        list(
            AuditLogModel.objects.filter(
                object_type=ObjectType.RECRUTEMENT, object_id=invalide.pk
            )
        )
        == []
    )
