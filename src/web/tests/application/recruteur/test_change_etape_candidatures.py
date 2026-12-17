import logging
from unittest.mock import patch
from uuid import uuid4

import pytest
from django.db import connection
from django.test.utils import CaptureQueriesContext

from application.recruteur.services.change_etape_candidatures import (
    change_etape_candidatures,
)
from domain.recruteur.value_objects.roles import AgentOrganismeRole
from infrastructure.django_apps.candidate.models.candidature import CandidatureModel
from infrastructure.django_apps.commons.enums import AuditAction
from infrastructure.django_apps.commons.models import AuditLogModel
from infrastructure.django_apps.recruteur.models.etape import EtapeModel
from infrastructure.factories.candidate.candidature_django_factory import (
    CandidatureDjangoFactory,
)
from infrastructure.factories.identite.organisme_django_factory import (
    create_organisme_with_agent,
)
from infrastructure.factories.recruteur.recrutement_django_factory import (
    RecrutementDjangoFactory,
)


def test_rolls_back_every_write_when_the_last_audit_log_fails(db):
    superviseur, organisme = create_organisme_with_agent(
        role=AgentOrganismeRole.SUPERVISEUR
    )
    recrutement = RecrutementDjangoFactory(organisme=organisme)
    origine, cible = list(EtapeModel.objects.filter(recrutement=recrutement))[:2]
    candidatures = CandidatureDjangoFactory.create_batch(2, etape=origine)
    create = AuditLogModel.objects.create
    appels = []

    def echoue_au_dernier_appel(**kwargs):
        appels.append(kwargs["action"])
        if kwargs["action"] == AuditAction.CANDIDATURES_ETAPE_CHANGED:
            raise RuntimeError("audit log write failed")
        create(**kwargs)

    with (
        patch.object(AuditLogModel.objects, "create", new=echoue_au_dernier_appel),
        pytest.raises(RuntimeError),
    ):
        change_etape_candidatures(
            organisme_id=organisme.id,
            recrutement_id=recrutement.pk,
            utilisateur=superviseur.utilisateur,
            etape_cible_id=cible.id,
            candidature_ids=[candidature.id for candidature in candidatures],
        )

    assert appels == [
        AuditAction.CANDIDATURE_ETAPE_CHANGED,
        AuditAction.CANDIDATURE_ETAPE_CHANGED,
        AuditAction.CANDIDATURES_ETAPE_CHANGED,
    ]
    assert set(
        CandidatureModel.objects.values_list("etape_id", "updated_by_recruteur")
    ) == {(origine.id, None)}
    assert not AuditLogModel.objects.exists()


def test_logs_each_candidature_absent_from_the_recrutement(db, caplog):
    superviseur, organisme = create_organisme_with_agent(
        role=AgentOrganismeRole.SUPERVISEUR
    )
    recrutement = RecrutementDjangoFactory(organisme=organisme)
    origine, cible = list(EtapeModel.objects.filter(recrutement=recrutement))[:2]
    candidature = CandidatureDjangoFactory(etape=origine)
    inconnue = uuid4()
    ailleurs = CandidatureDjangoFactory()

    with caplog.at_level(logging.INFO):
        _, echecs = change_etape_candidatures(
            organisme_id=organisme.id,
            recrutement_id=recrutement.pk,
            utilisateur=superviseur.utilisateur,
            etape_cible_id=cible.id,
            candidature_ids=[candidature.id, inconnue, ailleurs.id],
        )

    assert [candidature_id for candidature_id, _ in echecs] == [inconnue, ailleurs.id]
    messages = [
        record.getMessage()
        for record in caplog.records
        if "inaccessible" in record.getMessage()
    ]
    assert len(messages) == len(echecs)
    assert str(inconnue) in messages[0]
    assert str(ailleurs.id) in messages[1]
    assert str(candidature.id) not in " ".join(messages)


def test_locks_the_recrutement_and_the_candidatures(db):
    superviseur, organisme = create_organisme_with_agent(
        role=AgentOrganismeRole.SUPERVISEUR
    )
    recrutement = RecrutementDjangoFactory(organisme=organisme)
    origine, cible = list(EtapeModel.objects.filter(recrutement=recrutement))[:2]
    candidature = CandidatureDjangoFactory(etape=origine)

    with CaptureQueriesContext(connection) as requetes:
        change_etape_candidatures(
            organisme_id=organisme.id,
            recrutement_id=recrutement.pk,
            utilisateur=superviseur.utilisateur,
            etape_cible_id=cible.id,
            candidature_ids=[candidature.id],
        )

    verrous = [
        requete["sql"][requete["sql"].index(" FOR ") :]
        for requete in requetes.captured_queries
        if " FOR " in requete["sql"]
    ]
    assert sorted(verrous) == [
        ' FOR NO KEY UPDATE OF "recrutement"',
        ' FOR UPDATE OF "candidature"',
    ]


def test_locks_the_candidatures_in_primary_key_order(db):
    superviseur, organisme = create_organisme_with_agent(
        role=AgentOrganismeRole.SUPERVISEUR
    )
    recrutement = RecrutementDjangoFactory(organisme=organisme)
    origine, cible = list(EtapeModel.objects.filter(recrutement=recrutement))[:2]
    candidatures = CandidatureDjangoFactory.create_batch(2, etape=origine)

    with CaptureQueriesContext(connection) as requetes:
        change_etape_candidatures(
            organisme_id=organisme.id,
            recrutement_id=recrutement.pk,
            utilisateur=superviseur.utilisateur,
            etape_cible_id=cible.id,
            candidature_ids=[candidature.id for candidature in candidatures],
        )

    [verrou] = [
        requete["sql"]
        for requete in requetes.captured_queries
        if ' FOR UPDATE OF "candidature"' in requete["sql"]
    ]
    assert verrou[verrou.index(" ORDER BY ") :] == (
        ' ORDER BY "candidature"."id" ASC FOR UPDATE OF "candidature"'
    )
