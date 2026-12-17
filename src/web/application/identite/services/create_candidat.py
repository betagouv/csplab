from uuid import uuid4

from django.contrib.auth.hashers import make_password
from django.db import IntegrityError, transaction

from application.commons.services.log_action import log_action
from domain.identite.errors.candidat_errors import ProfilCandidatExisteDeja
from domain.identite.value_objects.email import normalize_email
from infrastructure.django_apps.commons.enums import ActorType, AuditAction, ObjectType
from infrastructure.django_apps.users.models import ProfilCandidatModel, UserModel


def create_candidat(
    *, email: str, prenom: str, nom: str, resume: str
) -> ProfilCandidatModel:
    email = normalize_email(email)
    with transaction.atomic():
        utilisateur, _ = UserModel.objects.get_or_create(
            email=email,
            defaults={
                "username": uuid4(),
                "first_name": prenom,
                "last_name": nom,
                "password": make_password(None),
            },
        )
        try:
            profil = ProfilCandidatModel.objects.create(
                utilisateur=utilisateur, resume=resume
            )
        except IntegrityError as exc:
            if "users_profilcandidatmodel_utilisateur_id_key" in str(exc):
                raise ProfilCandidatExisteDeja(email) from exc
            raise
        log_action(
            actor_id=utilisateur.username,
            actor_type=ActorType.CANDIDAT,
            object_type=ObjectType.USER,
            object_id=utilisateur.username,
            action=AuditAction.CANDIDAT_PROFILE_CREATED,
        )
    return profil
