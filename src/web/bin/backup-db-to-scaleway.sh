#!/usr/bin/env bash

set -euo pipefail

# ---------------------------------------------------------------------------
# backup-db-to-scaleway.sh <service> — Fetch the latest Scalingo backup of a
# csplab-{service} PostgreSQL database and archive it to Scaleway Object
# Storage. Shared by every service's cron job (see each service's cron.json).
#
# Required env vars (fetched from Scaleway Secret Manager under
# /{service}/{SCALEWAY_ENV} when SCALEWAY_ENV is set):
#   DB_BACKUP_SCALINGO_API_TOKEN            Scalingo API token
#   DB_BACKUP_SCALINGO_POSTGRESQL_ADDON_ID  UUID of the PostgreSQL addon (scalingo --app csplab-{service} addons)
#   DB_BACKUP_SCW_ACCESS_KEY_ID             Scaleway access key
#   DB_BACKUP_SCW_SECRET_ACCESS_KEY         Scaleway secret key
#   DB_BACKUP_SCW_BUCKET                    Target bucket name
#
# Optional env vars:
#   DB_BACKUP_SCALINGO_APP   Scalingo app name (default: csplab-{service})
#   DB_BACKUP_SCW_REGION     Scaleway region (default: fr-par)
#   DB_BACKUP_SCW_ENDPOINT   Scaleway S3 endpoint (default: https://s3.${DB_BACKUP_SCW_REGION}.scw.cloud)
#
# Requires the `scalingo` and `aws` CLIs to be installed and authenticated.
# ---------------------------------------------------------------------------

SERVICE="${1:?usage: backup-db-to-scaleway.sh <service>}"

LIB_DIR="$(dirname "${BASH_SOURCE[0]}")/../../../libs/scaleway_secrets"

# No-op unless SCALEWAY_ENV is set (same pattern as each service's
# bin/inject_scaleway_env.sh): pulls every secret under /{service}/{SCALEWAY_ENV}
# and exports it, so these DB_BACKUP_-scoped credentials live in Secret
# Manager alongside the rest of the service's config instead of being set by hand.
if [ -n "${SCALEWAY_ENV:-}" ]; then
  if [ "$SCALEWAY_ENV" = "prod" ] && [ -z "${SCALINGO_APPLICATION_ID:-}" ]; then
    echo "SCALEWAY_ENV=prod is only allowed on Scalingo (SCALINGO_APPLICATION_ID not set)" >&2
    exit 1
  fi
  if command -v uv >/dev/null 2>&1; then
    scaleway_env="$(uv run -q --project "$LIB_DIR" python -m scaleway_secrets.fetch "$SERVICE")"
  else
    scaleway_env="$(python -m scaleway_secrets.fetch "$SERVICE")"
  fi
  eval "$scaleway_env"
fi

SCALINGO_APP="${DB_BACKUP_SCALINGO_APP:-csplab-$SERVICE}"
SCW_REGION="${DB_BACKUP_SCW_REGION:-fr-par}"
SCW_ENDPOINT="${DB_BACKUP_SCW_ENDPOINT:-https://s3.${SCW_REGION}.scw.cloud}"
DOWNLOAD_ATTEMPTS=3
DOWNLOAD_RETRY_DELAY_SECONDS=30

install_scalingo_cli() {
  echo "📥 Installing Scalingo CLI…"
  if [[ "$(uname -s)" == "Darwin" ]] && command -v brew &>/dev/null; then
    brew install scalingo
  else
    curl -fsSO https://cli-dl.scalingo.com/install
    bash install -i $HOME/bin
  fi
}

install_aws_cli() {
  echo "📥 Installing AWS CLI…"
  if [[ "$(uname -s)" == "Darwin" ]] && command -v brew &>/dev/null; then
    brew install awscli
  else
    local zip="$HOME/awscliv2.zip"
    curl -fsSL "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "$zip"
    unzip -q "$zip" -d "$HOME"
    "$HOME/aws/install" -i "$HOME/aws-cli" -b "$HOME/bin"
  fi
}

for var in DB_BACKUP_SCALINGO_API_TOKEN DB_BACKUP_SCALINGO_POSTGRESQL_ADDON_ID DB_BACKUP_SCW_ACCESS_KEY_ID DB_BACKUP_SCW_SECRET_ACCESS_KEY DB_BACKUP_SCW_BUCKET; do
  if [[ -z "${!var:-}" ]]; then
    echo "❌ Missing required env var: $var"
    exit 1
  fi
done

# `scalingo login` hides a revoked token behind an unclear error: check it first.
token_status=$(printf 'user = ":%s"\n' "$DB_BACKUP_SCALINGO_API_TOKEN" |
  curl -sS -K - -o /dev/null -w '%{http_code}' -X POST https://auth.scalingo.com/v1/tokens/exchange || true)
if [[ "$token_status" == "401" ]]; then
  echo "❌ DB_BACKUP_SCALINGO_API_TOKEN no longer exists (HTTP 401 from auth.scalingo.com): it was revoked, expired, or its owner lost their Scalingo access." >&2
  echo "   A csplab-ops member creates an API token on their Scalingo account and stores it as DB_BACKUP_SCALINGO_API_TOKEN in Scaleway Secret Manager (/${SERVICE}/${SCALEWAY_ENV:-<env>})." >&2
  if [[ -n "${CRON_REPORT_REASON_FILE:-}" ]]; then
    echo scalingo_token_revoked >"$CRON_REPORT_REASON_FILE"
  fi
  exit 1
fi

WORKDIR=$(mktemp -d)
trap 'rm -rf "$WORKDIR"' EXIT

mkdir -p "$HOME/bin"
export PATH="$PATH:$HOME/bin"

command -v scalingo &>/dev/null || install_scalingo_cli
command -v aws &>/dev/null || install_aws_cli


scalingo login --api-token "$DB_BACKUP_SCALINGO_API_TOKEN"

echo "📦 Fetching latest backup for ${SCALINGO_APP} (addon ${DB_BACKUP_SCALINGO_POSTGRESQL_ADDON_ID})…"
for attempt in $(seq "$DOWNLOAD_ATTEMPTS"); do
  if scalingo --app "$SCALINGO_APP" --addon "$DB_BACKUP_SCALINGO_POSTGRESQL_ADDON_ID" \
    backups-download --output "$WORKDIR" --silent; then
    break
  fi
  echo "⚠️ Backup download failed (attempt ${attempt}/${DOWNLOAD_ATTEMPTS})." >&2
  if [[ "$attempt" == "$DOWNLOAD_ATTEMPTS" ]]; then
    exit 1
  fi
  rm -rf "${WORKDIR:?}"/*
  sleep "$DOWNLOAD_RETRY_DELAY_SECONDS"
done

BACKUP=$(ls -t "$WORKDIR"/* 2>/dev/null | head -1)
if [[ -z "$BACKUP" ]]; then
  echo "❌ No backup file was downloaded."
  exit 1
fi

DEST="s3://${DB_BACKUP_SCW_BUCKET}/${SCALINGO_APP}/$(date +%Y/%m)/$(basename "$BACKUP")"

echo "🚀 Uploading $(basename "$BACKUP") to ${DEST}…"
AWS_ACCESS_KEY_ID="$DB_BACKUP_SCW_ACCESS_KEY_ID" \
AWS_SECRET_ACCESS_KEY="$DB_BACKUP_SCW_SECRET_ACCESS_KEY" \
  aws s3 cp "$BACKUP" "$DEST" \
    --endpoint-url "$SCW_ENDPOINT" \
    --region "$SCW_REGION"

echo "✅ Done. Backup archived at ${DEST}."
