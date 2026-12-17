import json
from pathlib import Path
from typing import Any

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.db import transaction
from django.utils.text import slugify
from PIL import Image as PilImage
from wagtail import blocks
from wagtail.images.models import Image
from wagtail.models import Page, Site

from presentation.editorial.blocks import FREE_PAGE_BLOCKS
from presentation.editorial.models import FreePage
from presentation.editorial.rich_text import clean_block_value

BLOCKS = dict(FREE_PAGE_BLOCKS)
PAGE_KEYS = {"titre", "slug", "parent", "blocs"}
URL_FIELDS = {"url", "button_url"}
PAGE_LINK_PREFIX = "page:"
REPO_ROOT = Path(settings.BASE_DIR).parents[1]


class ImportPageError(Exception):
    def __init__(self, errors: list[str]):
        self.errors = errors
        super().__init__("\n".join(errors))


def read_json(path: Path) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ImportPageError([f"Fichier introuvable : {path}"]) from exc
    except json.JSONDecodeError as exc:
        raise ImportPageError(
            [f"JSON invalide, ligne {exc.lineno}, colonne {exc.colno} : {exc.msg}"]
        ) from exc
    if not isinstance(data, dict):
        raise ImportPageError(["Le fichier doit contenir un objet JSON."])
    return data


def import_page(data: dict[str, Any], base_dir: Path | None = None) -> FreePage:
    errors = _page_errors(data)
    if errors:
        raise ImportPageError(errors)
    with transaction.atomic():
        parent = _parent(data)
        stream_block = FreePage.body.field.stream_block
        raw_blocks, errors = _resolve_blocks(data["blocs"], base_dir or Path.cwd())
        errors += _unknown_block_errors(raw_blocks)
        if errors:
            raise ImportPageError(errors)
        children, errors = _clean_blocks(raw_blocks)
        if errors:
            raise ImportPageError(errors)
        page = FreePage(
            title=data["titre"],
            slug=data.get("slug") or slugify(data["titre"]),
            body=blocks.StreamValue(stream_block, children),
            live=False,
        )
        try:
            parent.add_child(instance=page)
        except ValidationError as exc:
            raise ImportPageError(_validation_messages("page", exc)) from exc
        page.save_revision()
    return page


def _page_errors(data: dict[str, Any]) -> list[str]:
    errors = [
        f"Clé inconnue à la racine : « {key} » "
        f"(attendu : {', '.join(sorted(PAGE_KEYS))})"
        for key in data
        if key not in PAGE_KEYS
    ]
    if not isinstance(data.get("titre"), str) or not data["titre"].strip():
        errors.append("« titre » est obligatoire (texte non vide).")
    if not isinstance(data.get("blocs"), list) or not data["blocs"]:
        errors.append("« blocs » est obligatoire (liste non vide).")
        return errors
    for position, item in enumerate(data["blocs"], start=1):
        if not isinstance(item, dict) or set(item) != {"type", "valeur"}:
            errors.append(
                f"Bloc {position} : attendu un objet avec exactement "
                "« type » et « valeur »."
            )
        elif item["type"] not in BLOCKS:
            errors.append(
                f"Bloc {position} : type inconnu « {item['type']} » "
                f"(types : {', '.join(BLOCKS)})."
            )
    return errors


def _parent(data: dict[str, Any]) -> Page:
    slug = data.get("parent")
    if slug is None:
        return Site.objects.get(is_default_site=True).root_page
    parent = Page.objects.filter(slug=slug).first()
    if parent is None:
        raise ImportPageError([f"Parent introuvable : aucune page de slug « {slug} »."])
    if not FreePage.can_create_at(parent):
        raise ImportPageError(
            [f"Une page libre ne peut pas être créée sous « {parent.title} »."]
        )
    return parent


def _resolve_blocks(items, base_dir):
    errors: list[str] = []
    resolved = []
    for position, item in enumerate(items, start=1):
        label = f"Bloc {position} ({item['type']})"
        resolved.append(
            {
                "type": item["type"],
                "value": _resolve(
                    BLOCKS[item["type"]], item["valeur"], label, base_dir, errors
                ),
            }
        )
    return resolved, errors


def _resolve(block, value, path, base_dir, errors):
    if isinstance(block, blocks.StructBlock) and isinstance(value, dict):
        return {
            name: _resolve(
                block.child_blocks[name], child, f"{path} › {name}", base_dir, errors
            )
            if name in block.child_blocks
            else child
            for name, child in value.items()
        }
    if isinstance(block, blocks.ListBlock) and isinstance(value, list):
        return [
            _resolve(block.child_block, child, f"{path} › {index}", base_dir, errors)
            for index, child in enumerate(value, start=1)
        ]
    if path.split(" › ")[-1] in URL_FIELDS:
        return _resolve_page_link(value, path, errors)
    if hasattr(block, "target_model") and block.target_model is Image:
        return _resolve_image(value, path, base_dir, errors)
    return value


def _resolve_page_link(value, path, errors):
    if not isinstance(value, str) or not value.startswith(PAGE_LINK_PREFIX):
        return value
    slug = value.removeprefix(PAGE_LINK_PREFIX)
    page = Page.objects.filter(slug=slug).first()
    if page is None:
        errors.append(f"{path} : aucune page de slug « {slug} ».")
        return value
    return page.full_url or value


def _resolve_image(value, path, base_dir, errors):
    if isinstance(value, str):
        image = Image.objects.filter(title=value).first()
        if image is None:
            errors.append(
                f"{path} : aucune image de la médiathèque intitulée « {value} »."
            )
            return None
        return image.pk
    if (
        isinstance(value, dict)
        and set(value) <= {"fichier", "titre"}
        and "fichier" in value
    ):
        return _import_image(value, path, base_dir, errors)
    errors.append(
        f"{path} : une image est un titre de la médiathèque (texte) "
        'ou un objet {"fichier": "chemin", "titre": "facultatif"}.'
    )
    return None


def _import_image(value, path, base_dir, errors):
    candidates = [Path(value["fichier"])]
    if not candidates[0].is_absolute():
        candidates = [base_dir / value["fichier"], REPO_ROOT / value["fichier"]]
    source = next((candidate for candidate in candidates if candidate.is_file()), None)
    if source is None:
        errors.append(f"{path} : fichier introuvable « {value['fichier']} ».")
        return None
    title = value.get("titre") or source.stem
    existing = Image.objects.filter(title=title).first()
    if existing:
        return existing.pk
    try:
        with PilImage.open(source) as picture:
            width, height = picture.size
    except OSError:
        errors.append(f"{path} : « {source.name} » n'est pas une image lisible.")
        return None
    image = Image.objects.create(
        title=title,
        file=ContentFile(source.read_bytes(), name=source.name),
        width=width,
        height=height,
    )
    return image.pk


def _unknown_block_errors(raw_blocks):
    errors: list[str] = []
    for position, item in enumerate(raw_blocks, start=1):
        _unknown_fields(
            BLOCKS[item["type"]],
            item["value"],
            f"Bloc {position} ({item['type']})",
            errors,
        )
    return errors


def _unknown_fields(block, value, path, errors):
    if isinstance(block, blocks.StructBlock) and isinstance(value, dict):
        for name, child in value.items():
            if name not in block.child_blocks:
                errors.append(
                    f"{path} : champ inconnu « {name} » "
                    f"(champs : {', '.join(block.child_blocks)})."
                )
            else:
                _unknown_fields(
                    block.child_blocks[name], child, f"{path} › {name}", errors
                )
    elif isinstance(block, blocks.ListBlock) and isinstance(value, list):
        for index, child in enumerate(value, start=1):
            _unknown_fields(block.child_block, child, f"{path} › {index}", errors)


def _clean_blocks(raw_blocks):
    errors: list[str] = []
    children = []
    for position, item in enumerate(raw_blocks, start=1):
        block = BLOCKS[item["type"]]
        label = f"Bloc {position} ({item['type']})"
        try:
            value = block.clean(block.to_python(item["value"]))
            value = block.to_python(
                clean_block_value(block, block.get_prep_value(value))
            )
        except ValidationError as exc:
            errors += _validation_messages(label, exc)
        except (TypeError, ValueError, KeyError, AttributeError):
            errors.append(f"{label} : valeur de forme inattendue, voir format-page.md.")
        else:
            children.append((item["type"], value))
    return children, errors


def _error_data(error):
    as_json_data = getattr(error, "as_json_data", None)
    return as_json_data() if as_json_data else {"messages": error.messages}


def _validation_messages(path, error):
    return _flatten(path, _error_data(error))


def _flatten(path, data):
    messages = [f"{path} : {message}" for message in data.get("messages", [])]
    for key, child in data.get("blockErrors", {}).items():
        step = int(key) + 1 if isinstance(key, int) else key
        messages += _flatten(f"{path} › {step}", child)
    return messages
