"""Structure attendue de la carte d'offre, commune aux trois pages."""

from html.parser import HTMLParser
from typing import Any

CARD_CLASSES = {"csplab-offer-card", "csplab-offer"}
FAVORITE_CLASS = "csplab-offer-card__favorite"
VERSANT_BADGES = {
    "fr-badge--blue-ecume",
    "fr-badge--green-emeraude",
    "fr-badge--purple-glycine",
}
VOID_TAGS = {"br", "img", "input", "hr", "meta", "link"}

Node = tuple[str, tuple[str, ...], list[Any]]

EXPECTED_CARD = (
    "div",
    ("fr-card", "fr-card--no-icon", "fr-enlarge-link", "csplab-offer-card"),
    [
        (
            "div",
            ("fr-card__body",),
            [
                (
                    "div",
                    ("fr-card__content",),
                    [
                        (
                            "h3",
                            ("fr-card__title",),
                            [("a", (), [])],
                        ),
                        (
                            "div",
                            ("fr-card__desc",),
                            [
                                (
                                    "p",
                                    ("fr-card__detail", "fr-icon-map-pin-2-line"),
                                    [],
                                ),
                                ("p", ("fr-card__detail", "fr-icon-user-line"), []),
                            ],
                        ),
                        (
                            "div",
                            ("fr-card__start",),
                            [
                                (
                                    "ul",
                                    ("fr-badges-group",),
                                    [
                                        (
                                            "li",
                                            (),
                                            [
                                                (
                                                    "p",
                                                    (
                                                        "fr-badge",
                                                        "fr-badge--no-icon",
                                                        "fr-badge--sm",
                                                        "fr-badge--versant",
                                                    ),
                                                    [],
                                                )
                                            ],
                                        )
                                    ],
                                ),
                                (
                                    "ul",
                                    ("fr-tags-group",),
                                    [("li", (), [("p", ("fr-tag", "fr-tag--sm"), [])])],
                                ),
                            ],
                        ),
                        (
                            "div",
                            ("fr-card__end",),
                            [("p", ("fr-card__detail", "fr-icon-calendar-line"), [])],
                        ),
                    ],
                )
            ],
        ),
        ("div", ("csplab-offer-card__favorite",), []),
    ],
)


def normalize(node: Node) -> Node:
    tag, classes, children = node
    classes = tuple(
        sorted(
            "fr-badge--versant" if name in VERSANT_BADGES else name for name in classes
        )
    )
    if FAVORITE_CLASS in classes:
        return tag, classes, []
    return tag, classes, [normalize(child) for child in children]


class _FirstCard(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.stack: list[list[Any]] = []
        self.card: Node | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        classes = tuple((dict(attrs).get("class") or "").split())
        if self.card is not None:
            return
        if not self.stack and not CARD_CLASSES & set(classes):
            return
        self.stack.append([tag, classes, []])
        if tag in VOID_TAGS:
            self.handle_endtag(tag)

    def handle_endtag(self, tag: str) -> None:
        if self.card is not None or not self.stack:
            return
        node = self.stack.pop()
        if self.stack:
            self.stack[-1][2].append(tuple(node))
        else:
            self.card = (node[0], node[1], node[2])


EXPECTED_SIGNATURE = normalize(EXPECTED_CARD)


def first_card_signature(html: str) -> Node | None:
    parser = _FirstCard()
    parser.feed(html)
    return normalize(parser.card) if parser.card else None
