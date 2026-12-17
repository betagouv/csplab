import re
from collections.abc import Mapping

FieldsMask = dict[str, "FieldsMask | None"]

_NAME = re.compile(r"\w+|\*")
_MAX_DEPTH = 2


class InvalidFieldsMask(ValueError):
    pass


def parse_fields_mask(raw: str) -> FieldsMask:
    try:
        mask, rest = _parse(re.sub(r"\s", "", raw))
        if rest:
            raise InvalidFieldsMask
    except InvalidFieldsMask:
        raise InvalidFieldsMask(f"X-Fields invalide : « {raw} ».") from None
    return mask


def _parse(text: str, depth: int = 0) -> tuple[FieldsMask, str]:
    mask: FieldsMask = {}
    while True:
        match = _NAME.match(text)
        if not match:
            raise InvalidFieldsMask
        text = text[match.end() :]
        submask = None
        if text.startswith("{"):
            if depth >= _MAX_DEPTH:
                raise InvalidFieldsMask
            submask, text = _parse(text[1:], depth + 1)
            if not text.startswith("}"):
                raise InvalidFieldsMask
            text = text[1:]
        mask[match.group()] = submask
        if not text.startswith(","):
            return mask, text
        text = text[1:]


def resolve_fields_mask(
    mask: FieldsMask, allowed: Mapping[str, frozenset[str] | None]
) -> FieldsMask:
    if "*" in mask:
        mask = dict.fromkeys(allowed) | mask
        del mask["*"]
    refused = []
    for name, submask in mask.items():
        if name not in allowed:
            refused.append(name)
        elif submask is not None:
            subfields = allowed[name] or frozenset()
            refused += [
                f"{name}.{subname}"
                for subname, subsubmask in submask.items()
                if subname not in subfields | {"*"} or subsubmask is not None
            ]
    if refused:
        raise InvalidFieldsMask(
            "Champs inconnus ou non exposés dans X-Fields : " + ", ".join(refused) + "."
        )
    return {
        name: None if submask is None or "*" in submask else submask
        for name, submask in mask.items()
    }


def apply_fields_mask(data: dict, mask: FieldsMask) -> dict:
    return {
        name: _apply_submask(value, mask[name])
        for name, value in data.items()
        if name in mask
    }


def _apply_submask(value, submask: FieldsMask | None):
    if submask is None or value is None:
        return value
    if isinstance(value, list):
        return [_apply_submask(item, submask) for item in value]
    return {name: item for name, item in value.items() if name in submask}
