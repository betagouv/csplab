from datetime import UTC, datetime
from uuid import uuid4

import pytest
from referentiel.value_objects.verse import Verse

from application.ingestion.services.list_public_organismes_tree import (
    list_public_organismes_tree,
)
from application.ingestion.services.list_public_parent_organismes import (
    list_public_parent_organismes,
)
from infrastructure.factories.identite.organisme_django_factory import (
    OrganismeDjangoFactory,
)


def _organisme(nom, parent=None, **kwargs):
    return OrganismeDjangoFactory(
        nom=nom,
        parent_id=parent and parent.id,
        **{"referentiel": "DILA", **kwargs},
    )


def _localisation(department):
    return {"area": "EU", "country": "FRA", "region": "94", "department": department}


def _names(organismes):
    return [organisme.nom for organisme in organismes]


def _names_in_path(organismes):
    return [organisme.tree_path[::2] for organisme in organismes]


@pytest.fixture
def ministry(db):
    return _organisme("Ministère de la Culture")


@pytest.fixture
def directorate(ministry):
    return _organisme("Direction des archives", ministry)


@pytest.fixture
def service(directorate):
    return _organisme("Archives nationales", directorate)


class TestTreeOrder:
    def test_descendants_follow_their_parent(self, service):
        _organisme("Zoo")
        _organisme("Aéroport")

        organismes = list(list_public_organismes_tree())

        assert _names(organismes) == [
            "Aéroport",
            "Ministère de la Culture",
            "Direction des archives",
            "Archives nationales",
            "Zoo",
        ]

    def test_tree_path_goes_from_the_root_to_the_organisme(
        self, ministry, directorate, service
    ):
        paths = [o.tree_path for o in list_public_organismes_tree()]

        path = []
        for organisme in (ministry, directorate, service):
            path += [organisme.nom, str(organisme.id)]
        assert paths == [path[:2], path[:4], path]

    def test_children_of_homonyms_stay_with_their_own_parent(self, db):
        parents = [_organisme("Préfecture"), _organisme("Préfecture")]
        for parent in parents:
            _organisme("Service", parent)

        organismes = list(list_public_organismes_tree())

        assert _names(organismes) == ["Préfecture", "Service"] * 2
        assert organismes[1].parent_id == organismes[0].id
        assert organismes[3].parent_id == organismes[2].id

    def test_unknown_parent_makes_a_root(self, db):
        OrganismeDjangoFactory(nom="Perdu", referentiel="DILA", parent_id=uuid4())

        assert _names_in_path(list_public_organismes_tree()) == [["Perdu"]]

    @pytest.mark.parametrize(
        "hidden",
        [{"supprime_le": datetime(2026, 1, 1, tzinfo=UTC)}, {"referentiel": None}],
        ids=["deleted", "non_public"],
    )
    def test_tree_path_stops_at_a_hidden_organisme(self, db, hidden):
        root = _organisme("Racine")
        grandparent = _organisme("Masqué", root, **hidden)
        parent = _organisme("Direction", grandparent)
        _organisme("Service", parent)

        assert _names_in_path(list_public_organismes_tree()) == [
            ["Direction"],
            ["Direction", "Service"],
            ["Racine"],
        ]

    def test_cycle_does_not_loop(self, ministry, directorate):
        ministry.parent_id = directorate.id
        ministry.save()

        assert len(list_public_organismes_tree()) == 2  # noqa: PLR2004


class TestFilters:
    @pytest.mark.parametrize("siret", ["2620001", "17900016", "262 000 179", "000179"])
    def test_partial_siret(self, db, siret):
        _organisme("Trouvé", siret="26200017900016")
        _organisme("Autre", siret="13000548100018")

        assert _names(list_public_organismes_tree(siret=siret)) == ["Trouvé"]

    @pytest.mark.parametrize("name", ["hopital", "HÔPITAL", "hôpital d'annecy"])
    def test_name_ignores_case_accents_and_apostrophe_style(self, db, name):
        _organisme("Hôpital d’Annecy")
        _organisme("Mairie d'Annecy")

        assert _names(list_public_organismes_tree(name=name)) == ["Hôpital d’Annecy"]

    def test_several_departments(self, db):
        for code in ("2A", "2B", "75"):
            _organisme(code, localisation=_localisation(code))
        _organisme("Sans localisation", localisation=None)

        result = list_public_organismes_tree(departments=["2A", "75"])

        assert _names(result) == ["2A", "75"]

    def test_parent_returns_every_descendant_without_itself(
        self, ministry, directorate, service
    ):
        _organisme("Autre")

        result = list_public_organismes_tree(parent=ministry)

        assert _names(result) == [directorate.nom, service.nom]

    def test_filters_are_combined(self, ministry):
        expected = _organisme("Musée A", ministry, versant=Verse.FPE.value)
        _organisme("Musée B", ministry, versant=Verse.FPT.value)
        _organisme("Musée C", versant=Verse.FPE.value)
        _organisme("Musée D", ministry, referentiel="FINESS")

        result = list_public_organismes_tree(
            name="musee",
            versants=[Verse.FPE],
            referentiel="DILA",
            parent=ministry,
        )

        assert list(result) == [expected]


def test_deleted_and_non_public_organismes_are_excluded(ministry):
    _organisme("Supprimé", supprime_le=datetime(2026, 1, 1, tzinfo=UTC))
    _organisme("Hors référentiel", referentiel=None)

    assert list(list_public_organismes_tree()) == [ministry]


def test_parent_organismes_have_at_least_one_active_child(
    ministry, directorate, service
):
    childless = _organisme("Sans enfant")
    _organisme("Supprimé", childless, supprime_le=datetime(2026, 1, 1, tzinfo=UTC))

    assert list(list_public_parent_organismes()) == [directorate, ministry]
