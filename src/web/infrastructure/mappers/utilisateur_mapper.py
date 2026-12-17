from ddd.mapper_interface import IToDomainMapper

from domain.identite.entities.utilisateurs import Utilisateur
from infrastructure.django_apps.users.models import UserModel


class UtilisateurMapper(IToDomainMapper[UserModel, Utilisateur]):
    def to_domain(self, model: UserModel) -> Utilisateur:
        return Utilisateur(
            entity_id=model.username,
            email=model.email,
            prenom=model.first_name,
            nom=model.last_name,
            is_superuser=model.is_superuser,
            is_staff=model.is_staff,
        )
