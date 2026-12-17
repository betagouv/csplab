import html as html_lib
import re
from http import HTTPStatus
from uuid import uuid4

import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.test import Client
from django.urls import reverse
from wagtail.models import (
    Collection,
    GroupCollectionPermission,
    GroupPagePermission,
    Site,
)

from presentation.editorial.models import FreePage
from presentation.editorial.page_templates import PAGE_TEMPLATES


@pytest.fixture
def root(db):
    return Site.objects.get(is_default_site=True).root_page


@pytest.fixture
def free_page(root):
    return root.add_child(
        instance=FreePage(title="Page", slug="page-test", body=[], live=True)
    )


def _user(**fields):
    return get_user_model().objects.create_user(
        username=uuid4(), email=f"{uuid4().hex[:8]}@example.com", **fields
    )


@pytest.fixture
def editor(root):
    user = _user(is_staff=True)
    group = Group.objects.create(name="Rédacteur test")
    group.permissions.add(
        Permission.objects.get(
            content_type__app_label="wagtailadmin", codename="access_admin"
        )
    )
    for codename in ("add_page", "change_page", "publish_page"):
        GroupPagePermission.objects.create(
            group=group,
            page=root,
            permission=Permission.objects.get(
                content_type__app_label="wagtailcore", codename=codename
            ),
        )
    for app_label, codename in (
        ("wagtailimages", "add_image"),
        ("wagtailimages", "choose_image"),
        ("wagtaildocs", "add_document"),
        ("wagtaildocs", "choose_document"),
    ):
        GroupCollectionPermission.objects.create(
            group=group,
            collection=Collection.get_first_root_node(),
            permission=Permission.objects.get(
                content_type__app_label=app_label, codename=codename
            ),
        )
    group.permissions.add(Permission.objects.get(codename="add_advicetheme"))
    user.groups.add(group)
    return user


@pytest.fixture
def editor_client(client, editor):
    client.force_login(editor)
    return client


@pytest.fixture
def superuser_client(db):
    superuser_client = Client()
    superuser_client.force_login(_user(is_staff=True, is_superuser=True))
    return superuser_client


def _edit(client, page):
    return client.get(reverse("wagtailadmin_pages:edit", args=[page.id]))


def test_edit_screen_speaks_to_the_editor(editor_client, free_page):
    response = _edit(editor_client, free_page)

    html = response.content.decode()
    assert response.status_code == HTTPStatus.OK
    assert "Contenu de la page" in html
    assert "Référencement" in html
    assert "Votre page est une suite de blocs. Ajoutez, déplacez, modifiez." in html
    assert "Promotion" not in html
    assert "Body" not in html


def test_edit_screen_hides_the_menu_toggle_field(editor_client, free_page):
    html = _edit(editor_client, free_page).content.decode()

    assert "show_in_menus" not in html


def test_preview_panel_defaults_to_the_desktop_size(editor_client, free_page):
    html = _edit(editor_client, free_page).content.decode()

    checked = re.search(r'value="(\w+)"[^>]*?checked', html, re.DOTALL)
    assert checked.group(1) == "desktop"


def test_edit_screen_loads_the_light_theme_and_preview_defaults(
    editor_client, free_page
):
    html = _edit(editor_client, free_page).content.decode()

    assert "editorial/admin-defaults.js" in html
    assert "editorial/admin.css" in html


def test_blocks_start_collapsed():
    assert FreePage._meta.get_field("body").stream_block.meta.collapsed is True


@pytest.mark.parametrize(
    ("block", "label_format"),
    [
        ("section_title", "{title}"),
        ("banner", "{title}"),
        ("table", "{caption}"),
        ("image", "{alt}"),
        ("quote", "{text}"),
        ("alert", "{title}"),
        ("highlight", "{text}"),
    ],
)
def test_collapsed_block_shows_a_summary(block, label_format):
    stream_block = FreePage._meta.get_field("body").stream_block

    assert stream_block.child_blocks[block].meta.label_format == label_format


def test_editor_menu_only_keeps_what_writes_a_page(editor_client, root):
    html = html_lib.unescape(
        editor_client.get(reverse("wagtailadmin_home")).content.decode()
    )

    for kept in ("Pages", "Images", reverse("editorial_templates")):
        assert kept in html
    for removed in ("Documents", "Fragments"):
        assert f'"label": "{removed}"' not in html


def test_editor_home_has_no_documents_counter(editor_client, superuser_client):
    counter = re.compile(r"\d+\s+Documents?")
    url = reverse("wagtailadmin_home")

    assert not counter.search(editor_client.get(url).content.decode())
    assert counter.search(superuser_client.get(url).content.decode())


def test_superuser_keeps_the_full_menu(superuser_client):
    html = html_lib.unescape(
        superuser_client.get(reverse("wagtailadmin_home")).content.decode()
    )

    for kept in ("Documents", "Fragments", "Rapports"):
        assert f'"label": "{kept}"' in html


def test_login_screen_carries_the_site_identity(client, db):
    html = client.get(reverse("wagtailadmin_login")).content.decode()

    assert "Espace rédacteur" in html
    assert "Choisir le service public" in html
    assert "Sign in to Wagtail" not in html


def test_template_list_offers_the_four_templates(editor_client):
    response = editor_client.get(reverse("editorial_templates"))

    html = html_lib.unescape(response.content.decode())
    assert response.status_code == HTTPStatus.OK
    for label in ("Actualité", "Événement", "Fiche métier", "Page d'information"):
        assert label in html


@pytest.mark.parametrize("template", list(PAGE_TEMPLATES))
def test_template_creates_a_prefilled_draft_and_opens_the_editor(
    editor_client, template
):
    response = editor_client.post(
        reverse("editorial_templates_create", args=[template])
    )

    page = FreePage.objects.get()
    assert response.status_code == HTTPStatus.FOUND
    assert response.url == reverse("wagtailadmin_pages:edit", args=[page.id])
    assert page.live is False
    assert len(page.body) > 0


def test_template_draft_renders_in_the_editor(editor_client):
    editor_client.post(reverse("editorial_templates_create", args=["evenement"]))
    page = FreePage.objects.get()

    assert _edit(editor_client, page).status_code == HTTPStatus.OK


def test_unknown_template_is_not_found(editor_client):
    response = editor_client.post(reverse("editorial_templates_create", args=["x"]))

    assert response.status_code == HTTPStatus.NOT_FOUND


def test_template_creation_needs_the_right_to_add_pages(client, root):
    user = _user(is_staff=True)
    group = Group.objects.create(name="Lecteur test")
    group.permissions.add(
        Permission.objects.get(
            content_type__app_label="wagtailadmin", codename="access_admin"
        )
    )
    user.groups.add(group)
    client.force_login(user)

    response = client.post(reverse("editorial_templates_create", args=["evenement"]))

    assert response.status_code == HTTPStatus.FOUND
    assert response.url == reverse("wagtailadmin_home")
    assert not FreePage.objects.exists()
