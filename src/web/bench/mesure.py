"""Mesure du chargement d'une ou plusieurs adresses (aucune hypothèse sur le site).

python bench/mesure.py http://127.0.0.1:8001/offres http://127.0.0.1:8001/offres/htmx
"""

# ruff: noqa: T201
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from banc import (
    Conditions,
    browser_session,
    format_range,
    load_metrics,
    new_page,
    repeat,
)
from playwright.sync_api import Browser

COLUMNS = (
    ("lcp", "LCP (ms)", 0),
    ("fcp", "FCP (ms)", 0),
    ("cls", "CLS", 3),
    ("tbt", "TBT (ms)", 0),
    ("requetes", "requêtes", 0),
    ("octets_transferes", "octets transférés", 0),
)


def measure_load(browser: Browser, url: str, conditions: Conditions) -> dict[str, Any]:
    context, page = new_page(browser, conditions)
    try:
        page.goto(url, wait_until="load")
        cold = load_metrics(page)
        page.goto(url, wait_until="load")
        return {"froid": cold, "chaud": load_metrics(page)}
    finally:
        context.close()


def run(
    urls: list[str], runs: int, conditions: Conditions
) -> dict[str, list[dict[str, Any]]]:
    with browser_session() as browser:
        return repeat(
            runs, urls, lambda url, _round: measure_load(browser, url, conditions)
        )


def table(results: dict[str, list[dict[str, Any]]], conditions: Conditions) -> str:
    count = len(next(iter(results.values())))
    lines = [
        f"Conditions : {conditions.label()} ; médiane [min–max] de {count} passages.",
        "",
        "| adresse | état | " + " | ".join(label for _, label, _ in COLUMNS) + " |",
        "|---|---|" + "---|" * len(COLUMNS),
    ]
    for url, passes in results.items():
        for state in ("froid", "chaud"):
            cells = [
                format_range([p[state][key] for p in passes], digits=digits)
                for key, _, digits in COLUMNS
            ]
            lines.append(f"| {url} | {state} | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("urls", nargs="+")
    parser.add_argument("--passages", type=int, default=9)
    parser.add_argument("--cpu", type=int, default=4)
    parser.add_argument("--reseau", choices=["aucun", "4g-lente"], default="4g-lente")
    parser.add_argument("--json", type=Path, help="écrit les passages bruts")
    args = parser.parse_args()
    conditions = Conditions(args.cpu, args.reseau)
    results = run(args.urls, args.passages, conditions)
    print(table(results, conditions))
    if args.json:
        args.json.write_text(json.dumps(results, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
