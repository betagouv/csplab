from uuid import UUID, uuid4

from django.contrib.auth.hashers import make_password
from django.db import IntegrityError, transaction

from application.commons.services.log_action import log_action
from application.identite.context_services.permission_service import (
    PermissionService,
)
from domain.identite.errors.agent_errors import ProfilAgentExisteDeja
from domain.identite.value_objects.email import normalize_email
from domain.identite.value_objects.permission_action import PermissionAction
from infrastructure.django_apps.commons.enums import ActorType, AuditAction, ObjectType
from infrastructure.django_apps.users.models import ProfilAgentModel, UserModel


def create_agent(
    *, email: str, organisme_id: UUID, utilisateur: UserModel
) -> ProfilAgentModel:
    PermissionService().authorize(
        action=PermissionAction.CREATE_AGENT,
        utilisateur=utilisateur,
        organisme_id=organisme_id,
    )
    email = normalize_email(email)
    with transaction.atomic():
        agent_utilisateur, _ = UserModel.objects.get_or_create(
            email=email,
            defaults={"username": uuid4(), "password": make_password(None)},
        )
        try:
            profil = ProfilAgentModel.objects.create(utilisateur=agent_utilisateur)
        except IntegrityError as exc:
            if "users_profilagentmodel_utilisateur_id_key" in str(exc):
                raise ProfilAgentExisteDeja(email) from exc
            raise
        log_action(
            actor_id=utilisateur.username,
            actor_type=ActorType.AGENT,
            object_type=ObjectType.USER,
            object_id=agent_utilisateur.username,
            action=AuditAction.AGENT_PROFILE_CREATED,
        )
    return profil
