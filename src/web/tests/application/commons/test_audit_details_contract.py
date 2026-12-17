import ast
import re
from pathlib import Path

import application
from infrastructure.django_apps.commons.enums import (
    AuditDetailCause,
    AuditDetailType,
    AuditRelatedType,
)
from presentation.recruteur.serializers import AuditLogDetailsSerializer

APPLICATION_DIR = Path(application.__path__[0])
LOG_ACTION_DEFINITION = APPLICATION_DIR / "commons" / "services" / "log_action.py"
CLOSED_VALUES = {
    "type": set(AuditDetailType.values),
    "related_type": set(AuditRelatedType.values),
    "cause": set(AuditDetailCause.values),
}


def _called_name(call: ast.Call) -> str | None:
    if isinstance(call.func, ast.Name):
        return call.func.id
    if isinstance(call.func, ast.Attribute):
        return call.func.attr
    return None


def _literal_key(node: ast.expr | None, where: str) -> str:
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    raise AssertionError(f"{where} : clé de details non littérale")


def _dict_items(node: ast.Dict, where: str) -> dict[str, ast.expr]:
    return {
        _literal_key(k, where): v for k, v in zip(node.keys, node.values, strict=True)
    }


def _is(node: ast.AST, name: str) -> bool:
    return isinstance(node, ast.Name) and node.id == name


def _assignments(function: ast.AST):
    for node in ast.walk(function):
        if isinstance(node, ast.Assign):
            yield from ((target, node.value) for target in node.targets)
        elif isinstance(node, ast.AnnAssign) and node.value is not None:
            yield node.target, node.value


def _variable_items(
    variable: ast.Name, function: ast.AST, where: str
) -> dict[str, ast.expr]:
    found: dict[str, ast.expr] = {}
    allowed = {id(variable)}
    for target, value in _assignments(function):
        if _is(target, variable.id):
            if not isinstance(value, ast.Dict):
                raise AssertionError(f"{where} : {variable.id} n'est pas un dict")
            allowed.add(id(target))
            found.update(_dict_items(value, where))
        elif isinstance(target, ast.Subscript) and _is(target.value, variable.id):
            allowed.add(id(target.value))
            found[_literal_key(target.slice, where)] = value
    for node in ast.walk(function):
        if isinstance(node, ast.Subscript) and isinstance(node.ctx, ast.Load):
            allowed.add(id(node.value))
        if not isinstance(node, ast.Name) or node.id != variable.id:
            continue
        if id(node) not in allowed:
            raise AssertionError(f"{where} : {variable.id} modifié ligne {node.lineno}")
    if not found:
        raise AssertionError(f"{where} : aucune définition littérale de {variable.id}")
    return found


def _details_of(call: ast.Call, function: ast.AST, where: str) -> dict[str, ast.expr]:
    details = next((kw.value for kw in call.keywords if kw.arg == "details"), None)
    if details is None:
        return {}
    if isinstance(details, ast.Dict):
        return _dict_items(details, where)
    if isinstance(details, ast.Name):
        return _variable_items(details, function, where)
    raise AssertionError(f"{where} : details n'est ni un dict ni une variable")


def _bound_names(tree: ast.Module) -> set[str]:
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            names |= {a.asname or a.name for a in node.names if a.name == "log_action"}
    return names


def _log_action_calls():
    for path in sorted(APPLICATION_DIR.rglob("*.py")):
        if path == LOG_ACTION_DEFINITION:
            continue
        tree = ast.parse(path.read_text())
        names = _bound_names(tree) | {"log_action"}
        for function in ast.walk(tree):
            if not isinstance(function, ast.FunctionDef | ast.AsyncFunctionDef):
                continue
            for call in ast.walk(function):
                if isinstance(call, ast.Call) and _called_name(call) in names:
                    where = f"{path.relative_to(APPLICATION_DIR)}:{call.lineno}"
                    yield where, function, call


def _mentions_by_text(source: str) -> int:
    return len(re.findall(r"\blog_action\b", source))


def _mentions_by_ast(source: str) -> int:
    mentions = 0
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.ImportFrom):
            mentions += (node.module or "").split(".").count("log_action")
            mentions += sum(a.name == "log_action" for a in node.names)
        elif isinstance(node, ast.Call) and _called_name(node) == "log_action":
            mentions += 1
    return mentions


def _files_where_text_and_ast_disagree() -> list[str]:
    return [
        str(path.relative_to(APPLICATION_DIR))
        for path in sorted(APPLICATION_DIR.rglob("*.py"))
        if path != LOG_ACTION_DEFINITION
        and _mentions_by_ast(path.read_text()) != _mentions_by_text(path.read_text())
    ]


def test_every_service_writes_details_within_the_serializer_contract():
    contract = set(AuditLogDetailsSerializer().fields)
    seen = 0

    for where, function, call in _log_action_calls():
        seen += 1
        for key, value in _details_of(call, function, where).items():
            assert key in contract, f"{where} : clé {key!r} hors contrat"
            if key in CLOSED_VALUES and isinstance(value, ast.Constant):
                message = f"{where} : {key}={value.value}"
                assert value.value in CLOSED_VALUES[key], message

    assert seen > 0
    assert _files_where_text_and_ast_disagree() == []
