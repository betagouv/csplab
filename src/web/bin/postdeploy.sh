#!/usr/bin/env bash

set -euo pipefail

export DJANGO_SETTINGS_MODULE="${DJANGO_SETTINGS_MODULE:-config.settings.base}"

echo "🗃️ Apply new migrations"
python3 manage.py migrate --noinput

echo "⏰ Report cron schedule to n8n"
bin/report_cron_schedule.py
