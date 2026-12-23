from http import HTTPStatus
from io import BytesIO
from xml.etree import ElementTree
from zipfile import ZipFile

import pytest
from django.urls import reverse

from infrastructure.factories.identite.organisme_django_factory import (
    OrganismeDjangoFactory,
)
from presentation.fret.views import EXPORT_HEADER, PAGINATE_BY

URL = reverse("fret:organismes")
EXPORT_URL = reverse("fret:organismes_export")


def _organisme(**kwargs):
    return OrganismeDjangoFactory(**{"referentiel": "DILA", **kwargs})


@pytest.fixture
def ministry(db):
    return _organisme(nom="Ministère de la Culture")


@pytest.fixture
def archives(ministry):
    return _organisme(nom="Archives nationales", parent_id=ministry.id)


def _rows(response):
    return [
        (row["level"], row["name"], "organisme" in row)
        for row in response.context["rows"]
    ]


@pytest.mark.parametrize("url", [URL, EXPORT_URL])
def test_pages_are_not_found_when_fret_is_disabled(client, db, settings, url):
    settings.FRET_ENABLED = False

    assert client.get(url).status_code == HTTPStatus.NOT_FOUND


def test_anonymous_sees_organismes_under_their_parent(client, ministry, archives):
    response = client.get(URL)

    assert response.status_code == HTTPStatus.OK
    assert _rows(response) == [(0, ministry.nom, True), (1, archives.nom, True)]


def test_parent_outside_the_results_is_shown_as_context(client, ministry, archives):
    response = client.get(URL, {"name": "archives"})

    assert response.context["paginator"].count == 1
    assert _rows(response) == [(0, ministry.nom, False), (1, archives.nom, True)]


def test_parent_is_repeated_on_the_next_page(client, ministry):
    for index in range(PAGINATE_BY):
        _organisme(nom=f"Service {index:02}", parent_id=ministry.id)

    response = client.get(URL, {"page": 2})

    assert _rows(response) == [
        (0, ministry.nom, False),
        (1, f"Service {PAGINATE_BY - 1}", True),
    ]


@pytest.mark.parametrize(
    "query",
    [
        {"name": "HOPITAL"},
        {"siret": "0179"},
        {"versants": ["FPH", "FPT"]},
        {"departments": ["2A", "2B"]},
        {"referentiel": "FINESS"},
    ],
)
def test_filters(client, ministry, query):
    expected = _organisme(
        nom="Hôpital de Bastia",
        siret="26200017900016",
        versant="FPH",
        referentiel="FINESS",
        localisation={"department": "2B"},
    )
    ministry.siret = "11004601800013"
    ministry.save()

    response = client.get(URL, query)

    assert list(response.context["page_obj"]) == [expected]
    assert "Haute-Corse (2B)" in response.content.decode()


def test_parent_filter(client, ministry, archives):
    _organisme(nom="Autre")

    response = client.get(URL, {"parent": ministry.id})

    assert list(response.context["page_obj"]) == [archives]


def test_parent_choices_show_the_siret(client, ministry, archives):
    content = client.get(URL).content.decode()

    assert f"{ministry.nom} ({ministry.siret})" in content


def test_htmx_request_returns_only_the_results(client, ministry, archives):
    response = client.get(URL, {"name": "archives"}, headers={"HX-Request": "true"})

    content = response.content.decode()
    assert content.strip().startswith("<h2")
    assert archives.siret in content
    assert "<form" not in content
    assert "HX-Request" in response["Vary"]


def test_htmx_history_restore_returns_the_whole_page(client, ministry):
    response = client.get(
        URL,
        headers={"HX-Request": "true", "HX-History-Restore-Request": "true"},
    )

    assert "<form" in response.content.decode()


def test_cycle_keeps_each_organisme_on_its_own_row(client, db):
    alpha = _organisme(nom="Alpha")
    beta = _organisme(nom="Beta", parent_id=alpha.id)
    alpha.parent_id = beta.id
    alpha.save()

    response = client.get(URL, {"name": "alpha"})

    assert {row["name"]: row.get("organisme") for row in response.context["rows"]} == {
        "Alpha": alpha,
        "Beta": None,
    }


def test_unknown_filter_value_is_ignored_with_an_error(client, ministry):
    response = client.get(URL, {"parent": "inconnu", "departments": "999"})

    assert response.status_code == HTTPStatus.OK
    assert list(response.context["page_obj"]) == [ministry]
    assert set(response.context["form"].errors) == {"parent", "departments"}


def test_page_links_to_the_ticket_form(client, db, settings):
    assert settings.CSPLAB_TICKET_FORM_URL in client.get(URL).content.decode()


def test_export_contains_every_filtered_organisme_as_text(client, ministry):
    for index in range(PAGINATE_BY + 1):
        _organisme(nom=f"=Service {index}", parent_id=ministry.id)
    leading_zero = _organisme(
        nom="=1+1",
        siret="00580017900016",
        parent_id=ministry.id,
        localisation={"department": "2B"},
    )

    response = client.get(EXPORT_URL, {"name": "="})

    assert response["Content-Disposition"] == 'attachment; filename="organismes.xlsx"'
    with ZipFile(BytesIO(response.getvalue())) as workbook:
        sheet = ElementTree.fromstring(  # noqa: S314
            workbook.read("xl/worksheets/sheet1.xml")
        )
    header, *rows = [
        ["".join(cell.itertext()) for cell in row]
        for row in sheet.iterfind(".//{*}row")
    ]
    assert header == EXPORT_HEADER
    assert len(rows) == PAGINATE_BY + 2
    assert [
        leading_zero.nom,
        "00580017900016",
        "FPE",
        "DILA",
        "Haute-Corse (2B)",
        "2",
        ministry.nom,
    ] in rows


def test_export_link_keeps_the_filters(client, ministry):
    response = client.get(URL, {"name": "culture"})

    assert f"{EXPORT_URL}?name=culture" in response.content.decode()
