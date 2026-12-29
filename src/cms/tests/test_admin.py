import re
from http import HTTPStatus

import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
from wagtail.models import Page

User = get_user_model()
PASSWORD = "motdepasse-de-test"  # noqa: S105


@pytest.fixture
def superuser(db):
    return User.objects.create_superuser("admin@example.com", PASSWORD)


def test_superuser_created_with_capitals_opens_the_admin_in_french(client, db):
    User.objects.create_superuser("Prenom.Nom@Example.com", PASSWORD)

    response = client.post(
        reverse("wagtailadmin_login"),
        {"username": "prenom.nom@example.com", "password": PASSWORD},
        follow=True,
    )

    assert response.resolver_match.view_name == "wagtailadmin_home"
    assert '<html lang="fr"' in response.content.decode()


def test_account_created_in_the_admin_has_a_lowercase_email(client, superuser):
    client.force_login(superuser)

    client.post(
        reverse("wagtailusers_users:add"),
        {
            "email": "Nouvelle.Personne@Example.com",
            "first_name": "Nouvelle",
            "last_name": "Personne",
            "password1": PASSWORD,
            "password2": PASSWORD,
        },
    )

    assert User.objects.filter(email="nouvelle.personne@example.com").exists()


def test_admin_calls_no_third_party(client, superuser):
    client.force_login(superuser)

    html = client.get(reverse("wagtailadmin_home")).content.decode()

    assert "w-upgrade" not in html
    assert not re.search(r'src="(https?:)?//', html)


def test_site_root_is_not_served(client, db):
    assert client.get("/").status_code == HTTPStatus.NOT_FOUND


def test_generated_slug_has_no_accent(db):
    page = Page.get_first_root_node().add_child(instance=Page(title="Été à Évry"))

    assert page.slug == "ete-a-evry"
