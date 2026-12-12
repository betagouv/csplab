import pytest
from playwright.sync_api import Page

from infrastructure.django_apps.candidate.models.candidature import CandidatureModel
from infrastructure.django_apps.commons.enums import AuditAction, ObjectType
from infrastructure.django_apps.commons.models import AuditLogModel
from infrastructure.django_apps.users.models import UserModel
from infrastructure.factories.commons.audit_log_django_factory import (
    AuditLogDjangoFactory,
)
from tests.presentation.ats.seed import AGENT_EMAILS, CANDIDAT_FIRST_NAME, SUPERVISEUR


@pytest.fixture
def superviseur_page(sign_in) -> Page:
    return sign_in(SUPERVISEUR)


@pytest.fixture
def candidature(recrutement) -> CandidatureModel:
    return CandidatureModel.objects.get(
        etape__recrutement=recrutement,
        candidat__utilisateur__first_name=CANDIDAT_FIRST_NAME,
    )


@pytest.fixture
def candidature_url(recrutement_url, candidature) -> str:
    return f"{recrutement_url}/candidatures/{candidature.pk}"


@pytest.fixture
def candidature_log(candidature) -> AuditLogModel:
    superviseur = UserModel.objects.get(email=AGENT_EMAILS[SUPERVISEUR])
    return AuditLogDjangoFactory.create(
        object_type=ObjectType.CANDIDATURE,
        object_id=candidature.id,
        action=AuditAction.CANDIDATURE_ETAPE_CHANGED,
        actor_id=superviseur.username,
    )
