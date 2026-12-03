import pytest

from presentation.api.fields_mask import (
    InvalidFieldsMask,
    apply_fields_mask,
    parse_fields_mask,
)


def test_parses_nested_fields():
    assert parse_fields_mask("a, b{x,y}") == {"a": None, "b": {"x": None, "y": None}}


def test_parses_the_star_as_a_field_name():
    assert parse_fields_mask("*,b{*}") == {"*": None, "b": {"*": None}}


@pytest.mark.parametrize(
    "raw", ["", " ", "a,", "a,,b", "a{b", "x,a{b", "a{b,}", "a}", "a{}", "a{b}c"]
)
def test_refuses_malformed_masks(raw):
    with pytest.raises(InvalidFieldsMask):
        parse_fields_mask(raw)


def test_applies_the_mask_to_lists_and_objects_in_field_order():
    data = {"a": 1, "b": [{"x": 1, "y": 2}], "c": 3}

    assert apply_fields_mask(data, {"b": {"x": None}, "a": None}) == {
        "a": 1,
        "b": [{"x": 1}],
    }
