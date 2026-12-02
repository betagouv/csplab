from unittest.mock import Mock, patch

import pytest

from application.recruteur.services.initialize_organisme_etapes import (
    initialize_organisme_etapes,
)
from domain.commons.services.audit_log_writer import AuditLogWriter
from domain.recruteur.value_objects.roles import AgentOrganismeRole
from infrastructure.django_apps.commons.models import AuditLogModel
from infrastructure.django_apps.recruteur.models.organisme import OrganismeModel
from infrastructure.factories.identite.organisme_django_factory import (
    create_organisme_with_agent,
)
from infrastructure.factories.recruteur.etapes_recrutement_factory import (
    EtapeRecrutementFactory,
)


def _audit_logs(organisme_id):
    return list(
        AuditLogModel.objects.filter(
            object_type="OrganismeRecruteur", object_id=organisme_id
        ).order_by("occurred_at")
    )


@patch.object(
    AuditLogWriter,
    "log_action",
    new=Mock(side_effect=RuntimeError("audit log write failed")),
)
def test_rolls_back_when_audit_log_fails(db):
    agent, organisme = create_organisme_with_agent(
        role=AgentOrganismeRole.SUPERVISEUR,
        etapes=EtapeRecrutementFactory.create_entity_batch(),
    )
    organisme.refresh_from_db()
    etapes_avant, updated_at_avant = organisme.etapes, organisme.updated_at

    with pytest.raises(RuntimeError):
        initialize_organisme_etapes(
            organisme_id=organisme.id, utilisateur=agent.utilisateur
        )

    organisme.refresh_from_db()
    assert organisme.etapes == etapes_avant
    assert organisme.updated_at == updated_at_avant


def test_does_not_log_when_save_fails(db):
    agent, organisme = create_organisme_with_agent(role=AgentOrganismeRole.SUPERVISEUR)

    with (
        patch.object(OrganismeModel, "save", side_effect=RuntimeError("save failed")),
        pytest.raises(RuntimeError),
    ):
        initialize_organisme_etapes(
            organisme_id=organisme.id, utilisateur=agent.utilisateur
        )

    assert _audit_logs(organisme.id) == []
