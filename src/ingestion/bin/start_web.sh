#!/usr/bin/env bash
set -euo pipefail

exec uvicorn api.main:app --host 0.0.0.0 --port $PORT --timeout-worker-healthcheck 15
