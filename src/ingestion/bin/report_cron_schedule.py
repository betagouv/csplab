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
    jobs = []
    for entry in json.loads(cron_file.read_text())["jobs"]:
        fields = entry["command"].split(maxsplit=5)
        args = shlex.split(fields[5])
        job = args[args.index(REPORTER) + 1]
        jobs.append(
            {"job": job, "schedule": " ".join(fields[:5]), "size": entry["size"]}
        )
    return jobs


def main() -> None:
    url = os.environ.get("CRON_REPORT_WEBHOOK_URL")
    if not url:
        return
    try:
        cron_file = Path(sys.argv[1]) if len(sys.argv) > 1 else CRON_FILE
        payload = {"app": os.environ["APP"], "jobs": reported_jobs(cron_file)}
        request = urllib.request.Request(  # noqa: S310
            url,
            data=json.dumps(payload).encode(),
            headers={
                "Content-Type": "application/json",
                "X-Webhook-Token": os.environ["CRON_REPORT_WEBHOOK_TOKEN"],
            },
        )
        urllib.request.urlopen(request, timeout=10).close()  # noqa: S310
    except Exception as error:
        sys.stderr.write(f"Could not report cron schedule to n8n: {error}\n")


if __name__ == "__main__":
    main()
