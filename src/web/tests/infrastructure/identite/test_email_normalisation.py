from uuid import uuid4

import pytest
from django.db import IntegrityError, transaction

from infrastructure.django_apps.users.models import ProfilAgentModel, UserModel
from infrastructure.factories.identite.agent_django_factory import AgentDjangoFactory
from infrastructure.factories.identite.utilisateur_django_factory import (
    UtilisateurDjangoFactory,
)

MIXED_CASE = "  Jean.DUPONT@EXAMPLE.COM  "
EXPECTED = "jean.dupont@example.com"


class TestUserModelSave:
    def test_lowercases_the_email(self, db):
        user = UserModel.objects.create(username=uuid4(), email=MIXED_CASE)

        user.refresh_from_db()
        assert user.email == EXPECTED

    def test_lowercases_on_update_too(self, db):
        user = UtilisateurDjangoFactory(email="initial@example.com")

        user.email = "AUTRE@EXAMPLE.COM"
        user.save()

        user.refresh_from_db()
        assert user.email == "autre@example.com"

    def test_rejects_a_case_variant_duplicate(self, db):
        UtilisateurDjangoFactory(email=EXPECTED)

        with pytest.raises(IntegrityError), transaction.atomic():
            UserModel.objects.create(username=uuid4(), email=MIXED_CASE)


class TestSearchByEmail:
    @pytest.fixture(name="agent")
    def agent_fixture(self, db):
        return AgentDjangoFactory(utilisateur__email=EXPECTED)

    def test_par_email_finds_whatever_the_case(self, agent):
        assert ProfilAgentModel.objects.par_email(MIXED_CASE).first() == agent


class TestLowercaseCheckConstraint:
    def test_rejects_a_write_that_bypasses_save(self, db):
        user = UtilisateurDjangoFactory(email="autre@example.com")

        with pytest.raises(IntegrityError), transaction.atomic():
            UserModel.objects.filter(pk=user.pk).update(email="AUTRE@EXAMPLE.COM")

    def test_rejects_a_padded_write_that_bypasses_save(self, db):
        user = UtilisateurDjangoFactory(email="autre@example.com")

        with pytest.raises(IntegrityError), transaction.atomic():
            UserModel.objects.filter(pk=user.pk).update(email="  autre@example.com  ")

    def test_accepts_a_lowercase_write_that_bypasses_save(self, db):
        user = UtilisateurDjangoFactory(email="autre@example.com")

        UserModel.objects.filter(pk=user.pk).update(
            email="nouvelle.adresse@example.com"
        )

        user.refresh_from_db()
        assert user.email == "nouvelle.adresse@example.com"
