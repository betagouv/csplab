from typing import Any

import pycountry
from pydantic_core import core_schema
from pydantic_extra_types.country import CountryAlpha3

# Kosovo has no ISO 3166-1 code: XKX is the user-assigned code used by the
# European Commission and most systems.
KOSOVO = "XKX"
KOSOVO_NAME = "Kosovo"

COUNTRY_CODES: frozenset[str] = frozenset(
    {country.alpha_3 for country in pycountry.countries} | {KOSOVO}
)


class Country(CountryAlpha3):
    def __str__(self):
        return super().__str__()

    @classmethod
    def _validate(cls, input_value: str, info: core_schema.ValidationInfo) -> Any:
        if input_value == KOSOVO:
            return cls(input_value)
        return super()._validate(input_value, info)

    @property
    def alpha2(self) -> str:
        return "XK" if self == KOSOVO else super().alpha2

    @property
    def numeric_code(self) -> str:
        if self == KOSOVO:
            raise ValueError("Kosovo has no ISO 3166-1 numeric code")
        return super().numeric_code

    @property
    def short_name(self) -> str:
        return KOSOVO_NAME if self == KOSOVO else super().short_name
