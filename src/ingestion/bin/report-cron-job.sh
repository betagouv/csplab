#!/usr/bin/env bash
# Scalingo only ships the service's directory: keep the copies in each bin/ identical.

set -uo pipefail

JOB="${1:?usage: report-cron-job.sh <job> <command> [args...]}"
shift

source "$(dirname "${BASH_SOURCE[0]}")/inject_scaleway_env.sh" || {
  echo "Could not load Scaleway secrets: cron job $JOB not run" >&2
  exit 1
}

# The job may write a short failure code to this file, sent to n8n as "reason".
CRON_REPORT_REASON_FILE=$(mktemp)
export CRON_REPORT_REASON_FILE
trap 'rm -f "$CRON_REPORT_REASON_FILE"' EXIT

started_at=$(date +%s)
"$@"
exit_code=$?
duration=$(($(date +%s) - started_at))
reason=$(head -c 64 "$CRON_REPORT_REASON_FILE" | tr -cd 'a-z0-9_')

if [ -n "${CRON_REPORT_WEBHOOK_URL:-}" ]; then
  printf '{"app":"%s","job":"%s","exitCode":%d,"durationSeconds":%d,"reason":"%s"}' \
    "${APP:-unknown}" "$JOB" "$exit_code" "$duration" "$reason" |
    curl -fsS --max-time 10 -X POST \
      -H "Content-Type: application/json" \
      -H "X-Webhook-Token: ${CRON_REPORT_WEBHOOK_TOKEN:-}" \
      --data @- "$CRON_REPORT_WEBHOOK_URL" >/dev/null ||
    echo "Could not report cron job $JOB to n8n" >&2
fi

exit "$exit_code"
