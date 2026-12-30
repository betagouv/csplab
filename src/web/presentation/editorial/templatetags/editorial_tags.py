import nh3
from django import template
from django.utils.safestring import SafeString, mark_safe

register = template.Library()

ALLOWED_TAGS = {"a", "b", "br", "em", "i", "li", "ol", "p", "strong", "sup", "ul"}
# Without the "*" key, nh3 keeps the lang and title attributes on every tag.
ALLOWED_ATTRIBUTES: dict[str, set[str]] = {"*": set(), "a": {"href"}}
ALLOWED_URL_SCHEMES = {"http", "https", "mailto"}


@register.filter
def paragraph_html(html: str) -> SafeString:
    cleaned = nh3.clean(
        html,
        tags=ALLOWED_TAGS,
        attributes=ALLOWED_ATTRIBUTES,
        url_schemes=ALLOWED_URL_SCHEMES,
        url_relative="deny",
        link_rel=None,
    )
    return mark_safe(cleaned)  # noqa: S308
