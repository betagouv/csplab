from unittest.mock import Mock
from uuid import uuid4

import pytest
from django.contrib import admin
from django.forms import CheckboxSelectMultiple, model_to_dict
from django.test import RequestFactory
from referentiel.exceptions.source_errors import MissingTalentsoftFieldsError
from referentiel.value_objects.source_type import SourceType

from infrastructure.django_apps.ingestion.admin import SourceAdmin
from infrastructure.django_apps.ingestion.models.source import (
    SourceFeature,
    SourceModel,
)
from infrastructure.factories.ingestion.source_django_factory import (
    SourceDjangoFactory,
)


@pytest.fixture
def source_admin():
    return SourceAdmin(SourceModel, admin.site)


@pytest.fixture
def request_():
    return RequestFactory().get("/")


def _source(**overrides):
    fields = {
        "id": uuid4(),
        "source_id": uuid4(),
        "slug": "talentsoft",
        "type": SourceType.TALENTSOFT.value,
        "client_id_front": "client_front",
        "client_id_back": "client_back",
        "base_url_front": "https://front.example.com",
        "base_url_back": "https://back.example.com",
    }
    fields.update(overrides)
    obj = SourceModel(**fields)
    obj.save = Mock()  # guard: must never reach persistence
    return obj


@pytest.mark.parametrize(
    "missing_field",
    [
        "client_id_front",
        "client_id_back",
        "base_url_front",
        "base_url_back",
    ],
)
def test_save_with_missing_talentsoft_field_is_rejected(
    source_admin, request_, missing_field
):
    source = _source(**{missing_field: None})

    with pytest.raises(MissingTalentsoftFieldsError):
        source_admin.save_model(request_, source, form=None, change=False)

    source.save.assert_not_called()


@pytest.mark.parametrize(
    "overrides",
    [
        pytest.param({}, id="valid-talentsoft"),
        pytest.param(
            {
                "type": SourceType.API.value,
                "client_id_front": None,
                "client_id_back": None,
                "base_url_front": None,
                "base_url_back": None,
            },
            id="api-with-missing-values",
        ),
    ],
)
def test_save_valid_source_is_persisted(source_admin, request_, overrides):
    source = _source(**overrides)

    source_admin.save_model(request_, source, form=None, change=False)

    source.save.assert_called_once()


@pytest.mark.parametrize(
    "features,is_valid",
    [
        ([], True),
        ([SourceFeature.MULTIPLE_CATEGORIES.value], True),
        (["unknown"], False),
    ],
)
def test_features_are_edited_with_checkboxes(
    db, source_admin, request_, features, is_valid
):
    source = SourceDjangoFactory()
    form_class = source_admin.get_form(request_, source, change=True)

    form = form_class(
        data={**model_to_dict(source), "features": features}, instance=source
    )

    assert isinstance(form.fields["features"].widget, CheckboxSelectMultiple)
    assert form.is_valid() is is_valid
    if is_valid:
        form.save()
        source.refresh_from_db()
        assert source.features == features
