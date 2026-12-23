#!/usr/bin/env python3
"""Measure the memory of a web process once Django and its URLs are loaded.

`measure` runs in the web virtualenv; `compare` only needs the standard library,
so CI can run this copy against the base branch too.
"""

import argparse
import json
import os
import resource
import statistics
import subprocess
import sys
import sysconfig
from pathlib import Path
from typing import Optional

RUNS = 3


def boot_and_report() -> dict:
    os.environ["DJANGO_SETTINGS_MODULE"] = "config.settings.base"
    sys.path.insert(0, os.getcwd())
    import django  # noqa: PLC0415

    django.setup()
    from django.core.wsgi import get_wsgi_application  # noqa: PLC0415
    from django.urls import get_resolver  # noqa: PLC0415

    get_wsgi_application()
    _ = get_resolver().url_patterns

    max_rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    rss_bytes = max_rss if sys.platform == "darwin" else max_rss * 1024
    site_packages = sysconfig.get_paths()["purelib"]
    packages = sorted(
        {
            name.split(".")[0]
            for name, module in list(sys.modules.items())
            if not name.startswith("_")
            and (getattr(module, "__file__", None) or "").startswith(site_packages)
        }
    )
    return {"rss_mb": round(rss_bytes / 1024 / 1024, 1), "packages": packages}


def measure(output: Path) -> None:
    runs = []
    for _ in range(RUNS):
        result = subprocess.run(  # noqa: S603
            [sys.executable, __file__, "boot"],
            stdout=subprocess.PIPE,
            text=True,
            check=True,
        )
        runs.append(json.loads(result.stdout.splitlines()[-1]))
    report = {
        "rss_mb": statistics.median(run["rss_mb"] for run in runs),
        "packages": runs[0]["packages"],
    }
    output.write_text(json.dumps(report, indent=2))
    sys.stdout.write(f"{report['rss_mb']} Mo, {len(report['packages'])} packages\n")


def compare(
    base_file: Path,
    head_file: Path,
    threshold_mb: float,
    head_sha: str,
    accepted_by: Optional[str],
) -> int:
    base = json.loads(base_file.read_text())
    head = json.loads(head_file.read_text())
    delta = round(head["rss_mb"] - base["rss_mb"], 1)
    added = sorted(set(head["packages"]) - set(base["packages"]))
    removed = sorted(set(base["packages"]) - set(head["packages"]))
    failed = delta > threshold_mb

    lines = [
        "## Mémoire d'un process web au démarrage",
        "",
        "| Branche de base | Cette PR | Écart | Seuil |",
        "|---|---|---|---|",
        (
            f"| {base['rss_mb']} Mo | {head['rss_mb']} Mo "
            f"| {delta:+} Mo | +{threshold_mb:g} Mo |"
        ),
        "",
    ]
    if added:
        lines.append(f"Packages chargés en plus : {', '.join(f'`{p}`' for p in added)}")
    if removed:
        lines.append(f"Packages plus chargés : {', '.join(f'`{p}`' for p in removed)}")
    if failed and accepted_by:
        lines += [
            "",
            f"⚠️ Hausse au-delà de {threshold_mb:g} Mo, acceptée par {accepted_by}.",
        ]
    elif failed:
        lines += [
            "",
            (
                f"❌ La mémoire au démarrage augmente de plus de {threshold_mb:g} Mo. "
                "Chaque worker gunicorn paie ce surcoût : importez la bibliothèque "
                "là où elle sert plutôt qu'au chargement du module."
            ),
            "",
            (
                "Si la hausse est justifiée, ou si la mesure se trompe : postez un "
                f"commentaire commençant par `/memoire-acceptee {head_sha[:7]}` avec "
                "la raison, puis relancez ce job (docs/guides/memoire_web.md)."
            ),
        ]
    sys.stdout.write("\n".join(lines) + "\n")
    return 1 if failed and not accepted_by else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("boot")
    measure_parser = commands.add_parser("measure")
    measure_parser.add_argument("--output", type=Path, required=True)
    compare_parser = commands.add_parser("compare")
    compare_parser.add_argument("base", type=Path)
    compare_parser.add_argument("head", type=Path)
    compare_parser.add_argument("--threshold-mb", type=float, required=True)
    compare_parser.add_argument("--head-sha", required=True)
    compare_parser.add_argument("--accepted-by")
    args = parser.parse_args()

    if args.command == "boot":
        sys.stdout.write(json.dumps(boot_and_report()) + "\n")
        return 0
    if args.command == "measure":
        measure(args.output)
        return 0
    return compare(
        args.base, args.head, args.threshold_mb, args.head_sha, args.accepted_by
    )


if __name__ == "__main__":
    sys.exit(main())
