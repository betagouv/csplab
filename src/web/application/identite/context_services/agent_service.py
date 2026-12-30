from uuid import UUID, uuid4

from django.contrib.auth.hashers import make_password
from django.db import transaction

from application.commons.services.log_action import log_action
from application.identite.context_services.permission_service import (
    PermissionService,
)
from domain.identite.value_objects.email import normalize_email
from domain.identite.value_objects.permission_action import PermissionAction
from infrastructure.django_apps.commons.enums import ActorType, AuditAction, ObjectType
from infrastructure.django_apps.users.models import ProfilAgentModel, UserModel


def get_or_create_agent(
    *, email: str, organisme_id: UUID, user: UserModel
) -> ProfilAgentModel:
    existing_agent = ProfilAgentModel.objects.par_email(email).first()
    if existing_agent:
        return existing_agent

    PermissionService().authorize(
        action=PermissionAction.CREATE_AGENT,
        utilisateur=user,
        organisme_id=organisme_id,
    )
    with transaction.atomic():
        agent_user, _ = UserModel.objects.get_or_create(
            email=normalize_email(email),
            defaults={"username": uuid4(), "password": make_password(None)},
        )
        agent, created = ProfilAgentModel.objects.get_or_create(utilisateur=agent_user)
        if created:
            log_action(
                actor_id=user.username,
                actor_type=ActorType.AGENT,
                object_type=ObjectType.USER,
                object_id=agent_user.username,
                action=AuditAction.AGENT_PROFILE_CREATED,
            )
    return agent
