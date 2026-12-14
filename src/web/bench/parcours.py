# ruff: noqa: E501
"""Le parcours « offres » en sept étapes, à la souris ou au clavier seul."""

from __future__ import annotations

import re
import time
import unicodedata
from collections.abc import Callable
from dataclasses import dataclass, field
from functools import partial
from typing import Any

from playwright.sync_api import Page

QUERY = "projet"
REGION = "Île-de-France"
STEP_TIMEOUT_MS = 30_000
TAB_LIMIT = 160
TOTAL = r"""
() => {
  for (const heading of document.querySelectorAll('h2')) {
    const found = heading.textContent.match(/(\d[\d\s  ]*)\s+offres?\s+d'emploi/);
    if (found) return Number(found[1].replace(/\D/g, ''));
  }
  return -1;
}
"""
IDS = r"""
() => [...document.querySelectorAll('h3 a[href]')]
  .map((link) => Number(new URL(link.href).pathname.split('/').filter(Boolean).pop()))
  .filter((id) => Number.isInteger(id))
"""
WAIT_TOTAL = (
    f"(total) => ({TOTAL})() === total && ({IDS})().length === Math.min(10, total)"
)
WAIT_IDS_DIFFERENT = f"(before) => {{ const ids = ({IDS})(); return ids.length > 0 && JSON.stringify(ids) !== JSON.stringify(before); }}"
WAIT_IDS_EQUAL = f"(expected) => JSON.stringify(({IDS})()) === JSON.stringify(expected)"
FOCUS_VISIBLE = """
() => {
  const element = document.activeElement;
  return [null, '::before', '::after'].some((pseudo) => {
    const style = getComputedStyle(element, pseudo);
    const outline = style.outlineStyle !== 'none' && parseFloat(style.outlineWidth) > 0;
    return outline || style.boxShadow !== 'none';
  });
}
"""
HTMX_IDLE = (
    "() => !document.querySelector('.htmx-settling, .htmx-swapping, .htmx-request')"
)
COUNT_IS_LIVE = r"""
() => {
  const live = '[aria-live]:not([aria-live=off]), [role=status], [role=alert]';
  return [...document.querySelectorAll(live)].some((region) =>
    /\d+\s+offres?/.test(region.textContent));
}
"""


class StepFailed(Exception):
    pass


@dataclass(frozen=True)
class Version:
    name: str
    path: str
    live: bool


@dataclass
class Outcome:
    timings: dict[str, float] = field(default_factory=dict)
    notes: dict[str, Any] = field(default_factory=dict)
    failures: list[str] = field(default_factory=list)


class Parcours:
    def __init__(
        self, page: Page, base: str, version: Version, *, keyboard: bool = False
    ) -> None:
        self.page = page
        self.base = base.rstrip("/")
        self.version = version
        self.keyboard = keyboard
        self.outcome = Outcome()
        self.first_page_ids: list[int] = []

    @property
    def url(self) -> str:
        return f"{self.base}{self.version.path}"

    def run(self, totals: dict[str, int]) -> Outcome:
        steps: list[tuple[str, Callable[[], None]]] = [
            ("1 charger", self.load),
            ("2 saisir « projet »", partial(self.search, totals["projet"])),
            ("3 télétravail", partial(self.telework, totals["projet_teletravail"])),
            ("4 page 2 puis retour", self.paginate),
            ("5 Île-de-France", partial(self.region, totals["projet_teletravail_idf"])),
            ("6 détail", self.detail),
            ("7 favori", self.favorite),
        ]
        for name, action in steps:
            started = time.perf_counter()
            try:
                action()
            except Exception as exc:
                self.outcome.failures.append(f"{name} : {type(exc).__name__}")
                self.outcome.notes[f"erreur {name}"] = str(exc)[:200]
                break
            self.outcome.timings[name] = (time.perf_counter() - started) * 1000
        return self.outcome

    def load(self) -> None:
        self.page.goto(self.url, wait_until="load")
        self.first_page_ids = self.page.evaluate(IDS)

    def search(self, total: int) -> None:
        if self.keyboard:
            self._tab_to("(el) => el.id === 'offers-q'", "recherche")
            self.page.keyboard.type(QUERY)
            if not self.version.live:
                self.page.keyboard.press("Enter")
        else:
            self.page.fill("#offers-q", QUERY)
            self._submit_if_needed()
        self._wait_total(total)

    def telework(self, total: int) -> None:
        if self.keyboard:
            self._tab_to("(el) => el.id === 'offers-teletravail'", "télétravail")
            self.page.keyboard.press("Space")
            self._keyboard_submit_if_needed()
        else:
            self.page.locator("label[for=offers-teletravail]").click()
            self._submit_if_needed()
        self._wait_total(total)
        self.outcome.notes["compteur annoncé (aria-live)"] = self.page.evaluate(
            COUNT_IS_LIVE
        )
        self.first_page_ids = self.page.evaluate(IDS)

    def paginate(self) -> None:
        before = self.page.evaluate(IDS)
        self._click_page("2")
        self.page.wait_for_function(
            WAIT_IDS_DIFFERENT, arg=before, polling="raf", timeout=STEP_TIMEOUT_MS
        )
        self._click_page("1")
        self.page.wait_for_function(
            WAIT_IDS_EQUAL, arg=before, polling="raf", timeout=STEP_TIMEOUT_MS
        )

    def region(self, total: int) -> None:
        if self.keyboard:
            self._tab_to("(el) => el.id === 'offers-lieu'", "région")
            self._select_with_keys()
            self._keyboard_submit_if_needed()
        else:
            self.page.select_option("#offers-lieu", REGION)
            self._submit_if_needed()
        self._wait_total(total)
        self.first_page_ids = self.page.evaluate(IDS)

    def detail(self) -> None:
        self.page.wait_for_function(HTMX_IDLE, polling="raf")
        link = self.page.locator("h3 a[href]").first
        if self.keyboard:
            self._tab_to("(el) => el.tagName === 'A' && !!el.closest('h3')", "détail")
            self.page.keyboard.press("Enter")
        else:
            link.click()
        self.page.get_by_role("heading", name="Missions").first.wait_for(
            state="visible", timeout=STEP_TIMEOUT_MS
        )

    def favorite(self) -> None:
        self.page.wait_for_function(HTMX_IDLE, polling="raf")
        if self.keyboard:
            self._tab_to("(el) => /Ajouter aux favoris/.test(el.textContent)", "favori")
            self.page.keyboard.press("Enter")
        else:
            self._favorite_scope().get_by_role(
                "button", name=re.compile("Ajouter aux favoris")
            ).first.click()
        self.page.get_by_role("button", name="Retirer des favoris").first.wait_for(
            state="visible", timeout=STEP_TIMEOUT_MS
        )
        self.page.reload(wait_until="load")
        self.page.get_by_role("button", name="Retirer des favoris").first.wait_for(
            state="visible", timeout=STEP_TIMEOUT_MS
        )

    def _favorite_scope(self):
        dialogs = self.page.locator("dialog[open]")
        return dialogs.first if dialogs.count() else self.page

    def _submit_if_needed(self) -> None:
        if not self.version.live:
            self.page.locator("form[role=search] button[type=submit]").click()

    def _keyboard_submit_if_needed(self) -> None:
        if not self.version.live:
            self._tab_to(
                "(el) => el.tagName === 'BUTTON' && el.type === 'submit' "
                "&& !!el.closest('form[role=search]')",
                "bouton Rechercher",
            )
            self.page.keyboard.press("Enter")

    def _wait_total(self, total: int) -> None:
        self.page.wait_for_function(
            WAIT_TOTAL, arg=total, polling="raf", timeout=STEP_TIMEOUT_MS
        )
        self.page.evaluate(
            "() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)))"
        )

    def _click_page(self, label: str) -> None:
        if self.keyboard:
            self._tab_to(
                "(el) => el.tagName === 'A' && !!el.closest('nav') "
                f"&& el.textContent.trim() === '{label}'",
                f"page {label}",
            )
            self.page.keyboard.press("Enter")
            return
        self.page.locator(
            "nav a", has_text=re.compile(rf"^\s*{label}\s*$")
        ).first.click()

    def _select_with_keys(self) -> None:
        self.page.keyboard.type(
            unicodedata.normalize("NFD", REGION)[:3].replace("\u0302", "")
        )
        value = self.page.evaluate("() => document.getElementById('offers-lieu').value")
        if value != REGION:
            raise StepFailed(f"région non choisie au clavier : {value!r}")

    def _tab_to(self, test: str, name: str) -> None:
        for key in ("Tab", "Shift+Tab"):
            for count in range(1, TAB_LIMIT + 1):
                self.page.keyboard.press(key)
                if self.page.evaluate(f"({test})(document.activeElement)"):
                    visible = self.page.evaluate(FOCUS_VISIBLE)
                    self.outcome.notes[f"touches pour atteindre {name}"] = count
                    if not visible:
                        self.outcome.failures.append(f"focus invisible : {name}")
                    return
        raise StepFailed(f"{name} inaccessible au clavier")
