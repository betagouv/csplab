import pytest
from pydantic import TypeAdapter, ValidationError

from referentiel.value_objects.country import Country

_adapter = TypeAdapter(Country)


@pytest.mark.parametrize("code", ["FRA", "DEU", "XKX"])
def test_country_accepts_iso_codes_and_kosovo(code):
    assert _adapter.validate_python(code) == code


@pytest.mark.parametrize("code", ["XXX", "XK", "KOS"])
def test_country_rejects_unknown_codes(code):
    with pytest.raises(ValidationError):
        _adapter.validate_python(code)


def test_kosovo_has_a_name_and_an_alpha2_code():
    kosovo = _adapter.validate_python("XKX")

    assert kosovo.short_name == "Kosovo"
    assert kosovo.alpha2 == "XK"


def test_iso_country_keeps_its_name_and_alpha2_code():
    germany = _adapter.validate_python("DEU")

    assert germany.short_name == "Germany"
    assert germany.alpha2 == "DE"


def test_kosovo_has_no_numeric_code():
    kosovo = _adapter.validate_python("XKX")

    with pytest.raises(ValueError, match="no ISO 3166-1 numeric code"):
        _ = kosovo.numeric_code
