#!/usr/bin/env python3
"""Send the cron jobs of cron.json to n8n, so it knows which signals to expect.

Run at postdeploy. Scalingo only ships the service's directory: keep the copies
in each bin/ identical. Never fails the deploy.
"""

import json
import os
import shlex
import sys
import urllib.request
from pathlib import Path

CRON_FILE = Path(__file__).resolve().parent.parent / "cron.json"
REPORTER = "bin/report-cron-job.sh"


def reported_jobs(cron_file: Path) -> list[dict[str, str]]:
    if not cron_file.exists():
        return []
    jobs = []
    for entry in json.loads(cron_file.read_text())["jobs"]:
        fields = entry["command"].split(maxsplit=5)
        schedule, args = " ".join(fields[:5]), shlex.split(fields[5])
        if REPORTER not in args:
            sys.stderr.write(f"Cron job not reported to n8n: {entry['command']}\n")
            continue
        job = args[args.index(REPORTER) + 1]
        jobs.append({"job": job, "schedule": schedule, "size": entry.get("size", "")})
    return jobs


def main() -> None:
    url = os.environ.get("CRON_REPORT_WEBHOOK_URL")
    if not url:
        return
    cron_file = Path(sys.argv[1]) if len(sys.argv) > 1 else CRON_FILE
    try:
        if not url.startswith(("https://", "http://")):
            raise ValueError(f"unsupported webhook URL scheme: {url}")
        jobs = reported_jobs(cron_file)
        payload = {"app": os.environ.get("APP", "unknown"), "jobs": jobs}
        request = urllib.request.Request(  # noqa: S310
            url,
            data=json.dumps(payload).encode(),
            headers={
                "Content-Type": "application/json",
                "X-Webhook-Token": os.environ.get("CRON_REPORT_WEBHOOK_TOKEN", ""),
            },
        )
        urllib.request.urlopen(request, timeout=10).close()  # noqa: S310
    except Exception as error:
        sys.stderr.write(f"Could not report cron schedule to n8n: {error}\n")


if __name__ == "__main__":
    main()
