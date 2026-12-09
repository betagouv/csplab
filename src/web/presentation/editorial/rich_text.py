import nh3
from django.utils.safestring import mark_safe
from wagtail.blocks import (
    ListBlock,
    RichTextBlock,
    StructBlock,
)
from wagtail.rich_text import expand_db_html

ALLOWED_TAGS = {"p", "br", "b", "strong", "i", "em", "ul", "ol", "li", "a"}
ALLOWED_ATTRIBUTES = {"a": {"href", "linktype", "id"}}
ALLOWED_URL_SCHEMES = {"http", "https", "mailto"}


def clean_rich_html(html: str) -> str:
    return nh3.clean(
        html,
        tags=ALLOWED_TAGS,
        attributes=ALLOWED_ATTRIBUTES,
        url_schemes=ALLOWED_URL_SCHEMES,
        link_rel=None,
    )


def render_rich_text(source: str):
    return mark_safe(clean_rich_html(expand_db_html(source)))  # noqa: S308


def clean_block_value(block, prep_value):
    if isinstance(block, RichTextBlock):
        return clean_rich_html(prep_value)
    if isinstance(block, StructBlock):
        return {
            name: clean_block_value(child, prep_value[name])
            for name, child in block.child_blocks.items()
            if name in prep_value
        }
    if isinstance(block, ListBlock):
        return [
            {**item, "value": clean_block_value(block.child_block, item["value"])}
            for item in prep_value
        ]
    return prep_value
