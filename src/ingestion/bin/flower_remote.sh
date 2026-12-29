#!/usr/bin/env bash
set -euo pipefail

# Usage: bin/flower_remote.sh <demo|prod>
#
# Flower is not exposed by the deployed service: run it on this machine,
# connected to the demo or prod Celery broker through a Scalingo SSH tunnel.

REGION="${SCALINGO_REGION:-osc-fr1}"
TUNNEL_PORT="${TUNNEL_PORT:-10000}"
FLOWER_PORT="${FLOWER_REMOTE_PORT:-5556}"

case "${1:-}" in
  demo) APP="csplab-ingestion-demo" ;;
  prod) APP="csplab-ingestion" ;;
  *) echo "Usage: bin/flower_remote.sh <demo|prod>" >&2; exit 1 ;;
esac

remote_url="$(scalingo --region "$REGION" --app "$APP" env-get SCALINGO_REDIS_URL 2>/dev/null | tail -n 1)"
if [[ "$remote_url" != rediss://* ]]; then
  echo "❌ Cannot read SCALINGO_REDIS_URL of $APP: run 'mise x scalingo-cli@1 -- scalingo login' and check your access to the app." >&2
  exit 1
fi
# Keep the credentials, point the host to the local end of the tunnel
local_url="$(sed -E "s#^(rediss://.*@)[^/]+#\1127.0.0.1:${TUNNEL_PORT}#" <<<"$remote_url")"

scalingo --region "$REGION" --app "$APP" db-tunnel -p "$TUNNEL_PORT" SCALINGO_REDIS_URL &
tunnel_pid=$!
trap 'kill "$tunnel_pid" 2>/dev/null || true' EXIT

for _ in $(seq 30); do
  nc -z 127.0.0.1 "$TUNNEL_PORT" 2>/dev/null && break
  kill -0 "$tunnel_pid" 2>/dev/null || { echo "❌ The SSH tunnel to $APP failed." >&2; exit 1; }
  sleep 1
done

echo "Flower on $APP: http://127.0.0.1:${FLOWER_PORT}"
REDIS_URL="$local_url" celery -A infrastructure.celery_app flower \
  --address=127.0.0.1 \
  --port="$FLOWER_PORT"
