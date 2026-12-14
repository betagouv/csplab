# ruff: noqa: E501
"""Briques du banc : navigateur, étranglement, métriques, poids, statistiques."""

from __future__ import annotations

import gzip
import statistics
from collections.abc import Callable, Iterator
from contextlib import contextmanager, suppress
from dataclasses import dataclass
from typing import Any

from playwright.sync_api import (
    Browser,
    BrowserContext,
    Page,
    Response,
    sync_playwright,
)

NETWORK_PROFILES: dict[str, dict[str, float] | None] = {
    "aucun": None,
    "4g-lente": {"latency": 150, "down": 1.6e6 / 8, "up": 0.75e6 / 8},
}
GZIP_LEVEL = 9
HTTP_OK = 200
OBSERVERS = """
(() => {
  const state = (window.__bench = { lcp: 0, fcp: 0, cls: 0, longTasks: [] });
  const watch = (type, handler) => {
    try {
      new PerformanceObserver((list) => list.getEntries().forEach(handler))
        .observe({ type, buffered: true });
    } catch (error) {}
  };
  watch('largest-contentful-paint', (e) => { state.lcp = e.startTime; });
  watch('paint', (e) => { if (e.name === 'first-contentful-paint') state.fcp = e.startTime; });
  watch('layout-shift', (e) => { if (!e.hadRecentInput) state.cls += e.value; });
  watch('longtask', (e) => { state.longTasks.push([e.startTime, e.duration]); });
})();
"""
RESOURCES = """
() => performance.getEntriesByType('resource').map((e) => ({
  url: e.name, type: e.initiatorType, transfer: e.transferSize,
  encoded: e.encodedBodySize, decoded: e.decodedBodySize,
}))
"""
NAVIGATION = """
() => {
  const n = performance.getEntriesByType('navigation')[0];
  return { transfer: n.transferSize, decoded: n.decodedBodySize,
           dcl: n.domContentLoadedEventEnd, load: n.loadEventEnd };
}
"""
FRAME = (
    "() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)))"
)
ASSET_TYPES = {"script", "stylesheet"}
ASSET_SUFFIXES = (".js", ".mjs", ".css")


@dataclass(frozen=True)
class Conditions:
    cpu: int = 1
    profile: str = "aucun"

    def label(self) -> str:
        parts = [f"processeur ×{self.cpu}" if self.cpu > 1 else "processeur libre"]
        parts.append(
            "4G lente" if self.profile == "4g-lente" else "réseau local sans latence"
        )
        return ", ".join(parts)


@contextmanager
def browser_session(headless: bool = True) -> Iterator[Browser]:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=headless)
        try:
            yield browser
        finally:
            browser.close()


def new_page(
    browser: Browser,
    conditions: Conditions | None = None,
    *,
    javascript: bool = True,
    context: BrowserContext | None = None,
) -> tuple[BrowserContext, Page]:
    if context is None:
        context = browser.new_context(
            java_script_enabled=javascript, viewport={"width": 1280, "height": 900}
        )
        if javascript:
            context.add_init_script(OBSERVERS)
    page = context.new_page()
    if conditions:
        throttle(context, page, conditions)
    return context, page


def throttle(context: BrowserContext, page: Page, conditions: Conditions) -> None:
    session = context.new_cdp_session(page)
    if conditions.cpu > 1:
        session.send("Emulation.setCPUThrottlingRate", {"rate": conditions.cpu})
    profile = NETWORK_PROFILES[conditions.profile]
    if profile:
        session.send("Network.enable")
        session.send(
            "Network.emulateNetworkConditions",
            {
                "offline": False,
                "latency": profile["latency"],
                "downloadThroughput": profile["down"],
                "uploadThroughput": profile["up"],
            },
        )


def load_metrics(page: Page) -> dict[str, Any]:
    page.wait_for_load_state("load")
    page.evaluate(FRAME)
    page.wait_for_timeout(600)
    state = page.evaluate("() => window.__bench")
    resources = page.evaluate(RESOURCES)
    navigation = page.evaluate(NAVIGATION)
    first_paint = state["fcp"]
    blocking = sum(
        max(0.0, duration - 50)
        for start, duration in state["longTasks"]
        if start >= first_paint
    )
    return {
        "lcp": state["lcp"],
        "fcp": first_paint,
        "cls": state["cls"],
        "tbt": blocking,
        "requetes": len(resources) + 1,
        "octets_transferes": navigation["transfer"]
        + sum(r["transfer"] for r in resources),
        "octets_js": _transferred(resources, (".js", ".mjs")),
        "octets_css": _transferred(resources, (".css",)),
    }


def _transferred(resources: list[dict[str, Any]], suffixes: tuple[str, ...]) -> int:
    return sum(
        r["transfer"] for r in resources if r["url"].split("?")[0].endswith(suffixes)
    )


class AssetRecorder:
    """Garde les réponses d'une page pour peser les fichiers servis (gzip -9)."""

    def __init__(self, page: Page) -> None:
        self.responses: list[Response] = []

        def collect(response: Response) -> None:
            self.responses.append(response)

        page.on("response", collect)

    def assets(self) -> dict[str, dict[str, Any]]:
        found: dict[str, dict[str, Any]] = {}
        for response in self.responses:
            path = response.url.split("?")[0]
            kind = _asset_kind(response, path)
            body = _body(response) if kind and response.status == HTTP_OK else None
            if kind is None or body is None:
                continue
            found[path] = {
                "type": kind,
                "brut": len(body),
                "gzip9": len(gzip.compress(body, GZIP_LEVEL)),
            }
        return found


def _body(response: Response) -> bytes | None:
    with suppress(Exception):
        return response.body()
    return None


def _asset_kind(response: Response, path: str) -> str | None:
    resource = response.request.resource_type
    if resource in ASSET_TYPES:
        return resource
    if resource in {"fetch", "xhr"} and path.endswith(".json"):
        return "json"
    if path.endswith(ASSET_SUFFIXES):
        return "script" if path.endswith((".js", ".mjs")) else "stylesheet"
    return None


def summarize(values: list[float]) -> dict[str, float]:
    return {
        "mediane": statistics.median(values),
        "min": min(values),
        "max": max(values),
        "n": len(values),
    }


def format_range(values: list[float], unit: str = "", digits: int = 0) -> str:
    if not values:
        return "n/d"
    stats = summarize(values)
    return (
        f"{stats['mediane']:.{digits}f}{unit} "
        f"[{stats['min']:.{digits}f}–{stats['max']:.{digits}f}]"
    )


def alternate(items: list[Any], round_index: int) -> list[Any]:
    shift = round_index % len(items)
    return items[shift:] + items[:shift]


def repeat(
    runs: int, versions: list[Any], run: Callable[[Any, int], Any]
) -> dict[Any, list[Any]]:
    """Un passage de chauffe écarté, puis `runs` passages comptés, versions alternées."""
    results: dict[Any, list[Any]] = {version: [] for version in versions}
    for round_index in range(runs + 1):
        for version in alternate(versions, round_index):
            outcome = run(version, round_index)
            if round_index > 0:
                results[version].append(outcome)
    return results
