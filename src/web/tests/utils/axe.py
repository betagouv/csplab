import json
import os
import re
from collections import defaultdict
from urllib.parse import urlparse

from axe_playwright_python.sync_playwright import Axe
from playwright.sync_api import Page

WCAG_A_AND_AA = {"type": "tag", "values": ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"]}
EVERY_RULE_BUT_CONTRAST = {
    "runOnly": WCAG_A_AND_AA,
    "rules": {
        "color-contrast": {"enabled": False},
        "region": {"enabled": True},
        "skip-link": {"enabled": True},
        "table-duplicate-name": {"enabled": True},
        "empty-table-header": {"enabled": True},
        "heading-order": {"enabled": True},
        "landmark-unique": {"enabled": True},
    },
    "resultTypes": ["violations"],
}
CONTRAST = {
    "runOnly": {"type": "rule", "values": ["color-contrast"]},
    "resultTypes": ["violations"],
}
# WCAG 1.4.3 exempts the text of an inactive component. axe misses the exemption
# when the text sits in a span of the label that wraps the disabled control.
ACTIVE_COMPONENTS = {"exclude": [["label:has(:disabled)"]]}

# The report keeps the results axe leaves to a human check, and the summary counts its
# rules by result type. Their paths come from the environment because
# assert_no_axe_violations only receives the page.
REPORT_PATH = os.environ.get("AXE_REPORT_PATH")
SUMMARY_PATH = os.environ.get("AXE_SUMMARY_PATH")
EVERY_RULE_FOR_REPORT = {"rules": {"color-contrast": {"enabled": False}}}
CONTRAST_FOR_REPORT = {"runOnly": {"type": "rule", "values": ["color-contrast"]}}
REPORTED_RESULTS = ("violations", "incomplete")
IMPACT_ORDER = ("critical", "serious", "moderate", "minor", None)
UUID = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")
reported_pages: list[dict] = []


def assert_no_axe_violations(page: Page) -> None:
    axe = Axe()
    everywhere = axe.run(page, options=EVERY_RULE_BUT_CONTRAST)
    contrast = axe.run(page, context=ACTIVE_COMPONENTS, options=CONTRAST)
    if REPORT_PATH:
        record_every_rule(axe, page)
    violations = [*everywhere.response["violations"], *contrast.response["violations"]]
    assert violations == [], f"axe found {len(violations)} violation(s):\n" + "\n".join(
        f"- [{violation['id']}] {violation['help']}: {violation['nodes'][0]['html']}"
        for violation in violations
    )


def record_every_rule(axe: Axe, page: Page) -> None:
    scans = [
        axe.run(page, options=EVERY_RULE_FOR_REPORT).response,
        axe.run(page, context=ACTIVE_COMPONENTS, options=CONTRAST_FOR_REPORT).response,
    ]
    reported_pages.append(
        {
            "test": os.environ["PYTEST_CURRENT_TEST"].split("::")[-1].split("[")[0],
            "path": UUID.sub(":id", urlparse(page.url).path),
            "engine": scans[0]["testEngine"]["version"],
            **{
                kind: [result for scan in scans for result in scan[kind]]
                for kind in REPORTED_RESULTS
            },
        }
    )


def write_axe_report(path: str) -> None:
    if not reported_pages:
        return
    titles = {"violations": "Violations", "incomplete": "À vérifier à la main"}
    lines = [
        f"# Rapport axe-core {reported_pages[0]['engine']}",
        "",
        (
            f"{len(reported_pages)} états de page contrôlés avec les règles par défaut"
            " d'axe, bonnes pratiques comprises."
        ),
    ]
    rule_counts = {}
    for kind, title in titles.items():
        by_rule: dict[str, list[tuple[dict, dict]]] = defaultdict(list)
        for reported in reported_pages:
            for result in reported[kind]:
                by_rule[result["id"]].append((reported, result))
        rule_counts[kind] = len(by_rule)
        lines += ["", f"## {title} ({len(by_rule)})", ""]
        if not by_rule:
            lines.append("Aucune.")
        first_results = {rule_id: pages[0][1] for rule_id, pages in by_rule.items()}
        for rule_id in sorted(
            by_rule,
            key=lambda rule_id: (
                IMPACT_ORDER.index(first_results[rule_id]["impact"]),
                rule_id,
            ),
        ):
            rule = first_results[rule_id]
            impact = rule["impact"] or "sans impact"
            lines.append(f"- [{rule_id}]({rule['helpUrl']}), {impact} : {rule['help']}")
            for reported, result in by_rule[rule_id]:
                html = " ".join(result["nodes"][0]["html"].split())[:120]
                lines.append(
                    f"  - `{reported['path']}`, {reported['test']}, "
                    f"{len(result['nodes'])} élément(s), "
                    f"dont `{html}`"
                )
    with open(path, "a", encoding="utf-8") as report:
        report.write("\n".join(lines) + "\n")
    if SUMMARY_PATH:
        with open(SUMMARY_PATH, "w", encoding="utf-8") as summary:
            json.dump(rule_counts, summary)
