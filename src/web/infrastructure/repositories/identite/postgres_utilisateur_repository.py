from domain.identite.entities.utilisateurs import Utilisateur
from domain.identite.errors.identite_errors import UtilisateurNexistePas
from domain.identite.repositories.utilisateur_repository_interface import (
    IUtilisateurRepository,
)
from infrastructure.django_apps.users.models import UserModel
from infrastructure.mappers.utilisateur_mapper import UtilisateurMapper


class PostgresUtilisateurRepository(IUtilisateurRepository):
    def __init__(self) -> None:
        self._mapper = UtilisateurMapper()

    def get_by_username(self, username) -> Utilisateur:
        try:
            utilisateur = UserModel.objects.get(username=username)
        except UserModel.DoesNotExist as e:
            raise UtilisateurNexistePas(username) from e
        return self._mapper.to_domain(utilisateur)
