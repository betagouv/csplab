"""Banc du parcours « offres » : trois versions du même parcours, une règle de décision.

python bench/parcours_offres.py --base http://127.0.0.1:8001 --sortie resultats/
"""

# ruff: noqa: T201
from __future__ import annotations

import argparse
import json
import re
import urllib.parse
from pathlib import Path
from typing import Any

from axe_playwright_python.sync_playwright import Axe
from banc import (
    AssetRecorder,
    Conditions,
    browser_session,
    format_range,
    load_metrics,
    new_page,
    repeat,
    summarize,
)
from parcours import QUERY, REGION, Parcours, Version
from playwright.sync_api import Browser, BrowserContext, Page

DEFAULT_VERSIONS = (
    Version("originale", "/offres", live=False),
    Version("htmx", "/offres/htmx", live=True),
    Version("mixte", "/offres/mixte", live=True),
)
LOGIN_PATH = "/candidate/connexion/franceconnect"
LOCAL = Conditions(cpu=4, profile="aucun")
SLOW_4G = Conditions(cpu=4, profile="4g-lente")
LCP_TOLERANCE = 1.10
FILTER_LIMIT_MS = 200
ISLAND_LIMIT_BYTES = 100_000
STEP_COUNT = 7
FILTER_STEPS = ("2 saisir « projet »", "3 télétravail", "5 Île-de-France")
QUERIES: list[dict[str, str]] = [
    {},
    {"q": QUERY},
    {"q": QUERY, "teletravail": "1"},
    {"q": QUERY, "teletravail": "1", "lieu": REGION},
    {"q": QUERY, "teletravail": "1", "page": "2"},
    {"q": "médical"},
]
IDS_IN_HTML = re.compile(r'<h3[^>]*>\s*<a[^>]*href="[^"]*?/(\d+)/?"', re.S)
TOTAL_IN_HTML = re.compile(r"(\d[\d\s  ]*)\s+offres?\s+d'emploi")
WCAG = {"type": "tag", "values": ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"]}
AXE_OPTIONS = {
    "runOnly": WCAG,
    "rules": {"color-contrast": {"enabled": False}},
    "resultTypes": ["violations"],
}
AXE_CONTRAST = {
    "runOnly": {"type": "rule", "values": ["color-contrast"]},
    "resultTypes": ["violations"],
}


def url_of(base: str, version: Version, params: dict[str, str] | None = None) -> str:
    query = f"?{urllib.parse.urlencode(params)}" if params else ""
    return f"{base.rstrip('/')}{version.path}{query}"


def log_in(browser: Browser, base: str) -> BrowserContext:
    context, page = new_page(browser)
    page.goto(f"{base.rstrip('/')}{LOGIN_PATH}", wait_until="load")
    page.close()
    return context


def oracle_totals(browser: Browser, base: str, original: Version) -> dict[str, int]:
    context, page = new_page(browser, javascript=False)
    try:
        totals = {}
        for key, params in {
            "projet": {"q": QUERY},
            "projet_teletravail": {"q": QUERY, "teletravail": "1"},
            "projet_teletravail_idf": {
                "q": QUERY,
                "teletravail": "1",
                "lieu": REGION,
            },
        }.items():
            page.goto(url_of(base, original, params), wait_until="load")
            totals[key] = _total_in(page.content())
        return totals
    finally:
        context.close()


def _total_in(html: str) -> int:
    found = TOTAL_IN_HTML.search(html)
    return int(re.sub(r"\D", "", found.group(1))) if found else -1


def one_pass(
    browser: Browser,
    base: str,
    version: Version,
    totals: dict[str, int],
    conditions: Conditions,
) -> dict[str, Any]:
    context = log_in(browser, base)
    try:
        _, page = new_page(browser, conditions, context=context)
        parcours = Parcours(page, base, version)
        outcome = parcours.run(totals)
        load = cold_load(browser, base, version, conditions)
        return {
            "etapes_ms": outcome.timings,
            "echecs": outcome.failures,
            "notes": outcome.notes,
            "chargement": load,
        }
    finally:
        context.close()


def cold_load(
    browser: Browser, base: str, version: Version, conditions: Conditions
) -> dict[str, Any]:
    context, page = new_page(browser, conditions)
    try:
        page.goto(url_of(base, version), wait_until="load")
        return load_metrics(page)
    finally:
        context.close()


def measure_steps(
    browser: Browser,
    base: str,
    versions: list[Version],
    totals: dict[str, int],
    passes: int,
    conditions: Conditions,
) -> dict[str, list[dict[str, Any]]]:
    results = repeat(
        passes,
        versions,
        lambda version, _round: one_pass(browser, base, version, totals, conditions),
    )
    return {version.name: runs for version, runs in results.items()}


def ids_and_total(html: str) -> tuple[list[int], int]:
    return [int(i) for i in IDS_IN_HTML.findall(html)], _total_in(html)


def check_without_javascript(
    browser: Browser, base: str, versions: list[Version]
) -> dict[str, Any]:
    context, page = new_page(browser, javascript=False)
    try:
        oracle = []
        for params in QUERIES:
            page.goto(url_of(base, versions[0], params), wait_until="load")
            oracle.append(ids_and_total(page.content()))
        report: dict[str, Any] = {}
        for version in versions:
            requetes = []
            for params, expected in zip(QUERIES, oracle, strict=True):
                page.goto(url_of(base, version, params), wait_until="load")
                requetes.append(
                    {
                        "requete": params,
                        "identiques_a_l_originale": ids_and_total(page.content())
                        == expected,
                    }
                )
            report[version.name] = {
                "requetes": requetes,
                **_interactive_without_javascript(page, base, version, oracle),
            }
        return report
    finally:
        context.close()


def _interactive_without_javascript(
    page: Page, base: str, version: Version, oracle: list[tuple[list[int], int]]
) -> dict[str, bool]:
    page.goto(url_of(base, version), wait_until="load")
    page.fill("#offers-q", QUERY)
    page.locator("form[role=search] button[type=submit]").click()
    page.wait_for_load_state("load")
    searched = ids_and_total(page.content()) == oracle[1]
    link = page.locator("h3 a[href]").first
    detail = False
    if link.count():
        raw = page.request.get(
            urllib.parse.urljoin(page.url, link.get_attribute("href"))
        )
        body = raw.text()
        detail = "<html" in body and "Missions" in body
    return {"recherche_par_formulaire": searched, "detail_page_complete": detail}


def axe_violations(page: Page) -> list[str]:
    axe = Axe()
    scans = [
        axe.run(page, options=AXE_OPTIONS),
        axe.run(page, options=AXE_CONTRAST),
    ]
    return [
        f"{violation['id']}: {violation['nodes'][0]['html'][:120]}"
        for scan in scans
        for violation in scan.response["violations"]
    ]


def check_axe(
    browser: Browser, base: str, version: Version, totals: dict[str, int]
) -> dict[str, list[str]]:
    context = log_in(browser, base)
    try:
        _, page = new_page(browser, LOCAL, context=context)
        parcours = Parcours(page, base, version)
        found: dict[str, list[str]] = {}
        parcours.load()
        found["liste"] = axe_violations(page)
        parcours.search(totals["projet"])
        parcours.telework(totals["projet_teletravail"])
        found["liste filtrée"] = axe_violations(page)
        parcours.detail()
        found["détail"] = axe_violations(page)
        parcours.favorite()
        page.goto(url_of(base, version), wait_until="load")
        found["liste après favori"] = axe_violations(page)
        return found
    finally:
        context.close()


def check_keyboard(
    browser: Browser, base: str, version: Version, totals: dict[str, int]
) -> dict[str, Any]:
    context = log_in(browser, base)
    try:
        _, page = new_page(browser, context=context)
        parcours = Parcours(page, base, version, keyboard=True)
        outcome = parcours.run(totals)
        return {
            "etapes_reussies": list(outcome.timings),
            "echecs": outcome.failures,
            "notes": outcome.notes,
        }
    finally:
        context.close()


def weigh(browser: Browser, base: str, version: Version) -> dict[str, Any]:
    context, page = new_page(browser)
    try:
        recorder = AssetRecorder(page)
        page.goto(url_of(base, version), wait_until="load")
        page.wait_for_timeout(800)
        return recorder.assets()
    finally:
        context.close()


def added_weight(
    version_assets: dict[str, Any], original_assets: dict[str, Any]
) -> dict[str, Any]:
    def name(url: str) -> str:
        return url.rsplit("/", 1)[-1]

    original_names = {name(url) for url in original_assets}
    added = {
        url: asset
        for url, asset in version_assets.items()
        if name(url) not in original_names
    }
    code = sum(a["gzip9"] for a in added.values() if a["type"] != "json")
    data = sum(a["gzip9"] for a in added.values() if a["type"] == "json")
    return {
        "fichiers_ajoutes": {name(url): asset for url, asset in added.items()},
        "code_gzip9": code,
        "donnees_gzip9": data,
        "total_gzip9": code + data,
    }


def median_of(runs: list[dict[str, Any]], getter) -> float | None:
    values = [v for run in runs if (v := getter(run)) is not None]
    return summarize(values)["mediane"] if values else None


def decide(results: dict[str, Any], versions: list[Version]) -> dict[str, Any]:
    original = versions[0].name
    reference_lcp = median_of(
        results["quatre_g"][original], lambda r: r["chargement"]["lcp"]
    )
    verdicts = {}
    for version in versions[1:]:
        name = version.name
        lcp = median_of(results["quatre_g"][name], lambda r: r["chargement"]["lcp"])
        filters = {
            step: median_of(
                results["local"][name], lambda r, s=step: r["etapes_ms"].get(s)
            )
            for step in FILTER_STEPS
        }
        no_js = results["sans_js"][name]
        no_js_ok = all(q["identiques_a_l_originale"] for q in no_js["requetes"]) and (
            no_js["recherche_par_formulaire"] and no_js["detail_page_complete"]
        )
        axe_ok = all(not v for v in results["axe"][name].values())
        keyboard = results["clavier"][name]
        keyboard_ok = (
            not keyboard["echecs"]
            and len(keyboard["etapes_reussies"]) == STEP_COUNT
            and keyboard["notes"].get("compteur annoncé (aria-live)") is True
        )
        weight = results["poids"][name]
        criteria = {
            "1 affichage": bool(
                lcp and reference_lcp and lcp <= LCP_TOLERANCE * reference_lcp
            ),
            "2 filtres": all(
                v is not None and v < FILTER_LIMIT_MS for v in filters.values()
            ),
            "3 sans JavaScript": no_js_ok,
            "4 axe": axe_ok,
            "5 clavier": keyboard_ok,
            "6 poids de l'îlot": weight["code_gzip9"] < ISLAND_LIMIT_BYTES,
        }
        verdicts[name] = {
            "criteres": criteria,
            "retenue": all(criteria.values()),
            "lcp_mediane": lcp,
            "lcp_reference": reference_lcp,
            "filtres_medianes": filters,
        }
    return verdicts


def report(results: dict[str, Any], versions: list[Version], totals: dict) -> str:
    lines = [
        "# Résultats : parcours « offres »\n",
        f"Totaux de référence : {totals}\n",
    ]
    for key, label in (("local", LOCAL.label()), ("quatre_g", SLOW_4G.label())):
        lines += [
            f"## Étapes ({label})\n",
            "| étape | " + " | ".join(v.name for v in versions) + " |",
        ]
        lines.append("|---|" + "---|" * len(versions))
        steps = list(next(iter(results[key].values()))[0]["etapes_ms"])
        for step in steps:
            cells = [
                format_range(
                    [
                        r["etapes_ms"][step]
                        for r in results[key][v.name]
                        if step in r["etapes_ms"]
                    ],
                    " ms",
                )
                for v in versions
            ]
            lines.append(f"| {step} | " + " | ".join(cells) + " |")
        lines.append("")
    lines += ["## Chargement à froid (4G lente, processeur ×4)\n"]
    lines.append("| mesure | " + " | ".join(v.name for v in versions) + " |")
    lines.append("|---|" + "---|" * len(versions))
    for key, label, digits in (
        ("lcp", "LCP (ms)", 0),
        ("fcp", "FCP (ms)", 0),
        ("cls", "CLS", 3),
        ("tbt", "TBT (ms)", 0),
        ("requetes", "requêtes", 0),
        ("octets_transferes", "octets transférés", 0),
    ):
        cells = [
            format_range(
                [r["chargement"][key] for r in results["quatre_g"][v.name]],
                digits=digits,
            )
            for v in versions
        ]
        lines.append(f"| {label} | " + " | ".join(cells) + " |")
    lines += ["", "## Verdict contre la règle de décision\n"]
    for name, verdict in results["verdict"].items():
        lines.append(
            f"### {name} : {'RETENUE' if verdict['retenue'] else 'NON RETENUE'}\n"
        )
        for criterion, passed in verdict["criteres"].items():
            lines.append(f"- {criterion} : {'oui' if passed else 'NON'}")
        lines.append("")
    return "\n".join(lines)


def _save(folder: Path, results: dict[str, Any]) -> None:
    (folder / "resultats.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=1, default=str)
    )


def parse_versions(specs: list[str]) -> list[Version]:
    if not specs:
        return list(DEFAULT_VERSIONS)
    versions = []
    for spec in specs:
        name, _, rest = spec.partition("=")
        path, _, live = rest.partition(":")
        versions.append(Version(name, path, live == "live"))
    return versions


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default="http://127.0.0.1:8001")
    parser.add_argument("--passages", type=int, default=9)
    parser.add_argument("--sortie", type=Path, default=Path("resultats"))
    parser.add_argument(
        "--version",
        action="append",
        default=[],
        help="nom=/chemin[:live] ; la première version est la référence",
    )
    parser.add_argument("--seulement", nargs="*", default=[])
    args = parser.parse_args()
    versions = parse_versions(args.version)
    args.sortie.mkdir(parents=True, exist_ok=True)
    wanted = set(args.seulement)

    def selected(name: str) -> bool:
        return not wanted or name in wanted

    results: dict[str, Any] = {}
    with browser_session() as browser:
        totals = oracle_totals(browser, args.base, versions[0])
        print("totaux de référence", totals, flush=True)
        results["totaux"] = totals
        if selected("etapes"):
            results["local"] = measure_steps(
                browser, args.base, versions, totals, args.passages, LOCAL
            )
            print("étapes locales faites", flush=True)
            results["quatre_g"] = measure_steps(
                browser, args.base, versions, totals, args.passages, SLOW_4G
            )
            print("étapes 4G faites", flush=True)
        _save(args.sortie, results)
        if selected("sans_js"):
            results["sans_js"] = check_without_javascript(browser, args.base, versions)
        _save(args.sortie, results)
        if selected("axe"):
            results["axe"] = {
                v.name: check_axe(browser, args.base, v, totals) for v in versions
            }
        _save(args.sortie, results)
        if selected("clavier"):
            results["clavier"] = {
                v.name: check_keyboard(browser, args.base, v, totals) for v in versions
            }
        _save(args.sortie, results)
        if selected("poids"):
            weights = {v.name: weigh(browser, args.base, v) for v in versions}
            results["poids"] = {
                v.name: added_weight(weights[v.name], weights[versions[0].name])
                for v in versions
            }
            results["poids_complets"] = weights
    if {"local", "quatre_g", "sans_js", "axe", "clavier", "poids"} <= results.keys():
        results["verdict"] = decide(results, versions)
        (args.sortie / "rapport.md").write_text(report(results, versions, totals))
    (args.sortie / "resultats.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=1, default=str)
    )
    print(
        json.dumps(
            results.get("verdict", "mesures partielles"), ensure_ascii=False, indent=1
        )
    )


if __name__ == "__main__":
    main()
