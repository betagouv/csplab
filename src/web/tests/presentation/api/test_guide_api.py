import pytest
import yaml
from django.conf import settings
from referentiel.value_objects.diploma import DIPLOMA_LEVEL_LABELS

_HTTP_METHODS = {"get", "post", "put", "patch", "delete"}


def _operations() -> list[tuple[str, str, dict]]:
    schema = yaml.safe_load((settings.STATIC_DIR / "api" / "schema.yaml").read_text())
    return [
        (method.upper(), path, operation)
        for path, operations in schema["paths"].items()
        for method, operation in operations.items()
        if method in _HTTP_METHODS
    ]


def _is_csplab_only(operation: dict) -> bool:
    return bool(operation.get("x-badges"))


def _guide() -> str:
    return (settings.STATIC_DIR / "api" / "guide_api.md").read_text()


@pytest.mark.parametrize(
    "route",
    [
        f"{method} {path}"
        for method, path, operation in _operations()
        if not _is_csplab_only(operation)
    ],
)
def test_guide_mentions_every_partner_route(route):
    assert f"`{route}`" in _guide()


@pytest.mark.parametrize(
    "route",
    [
        f"{method} {path}"
        for method, path, operation in _operations()
        if _is_csplab_only(operation)
    ],
)
def test_guide_never_mentions_csplab_only_route(route):
    assert route not in _guide()


@pytest.mark.parametrize(
    "path",
    sorted(
        {
            path
            for _, path, _ in _operations()
            if all(_is_csplab_only(op) for _, p, op in _operations() if p == path)
        }
    ),
)
def test_guide_never_mentions_csplab_only_path(path):
    assert path not in _guide()


@pytest.mark.parametrize("level, label", DIPLOMA_LEVEL_LABELS.items())
def test_guide_documents_every_diploma_level(level, label):
    assert f"| `{level}` | {label} |" in _guide()
