#!/usr/bin/env bash
set -euo pipefail

# Defaults
HOST="${UVICORN_HOST:-0.0.0.0}"
PORT="${UVICORN_PORT:-8000}"
LOG_LEVEL="${UVICORN_LOG_LEVEL:-info}"
RELOAD="--reload"
MODULE="${UVICORN_MODULE:-main_health:app}"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --prod)
      RELOAD=""
      shift
      ;;
    --host)
      HOST="$2"; shift 2;;
    --port)
      PORT="$2"; shift 2;;
    --log-level)
      LOG_LEVEL="$2"; shift 2;;
    -h|--help)
      echo "Usage: $0 [--prod] [--host HOST] [--port PORT] [--log-level LEVEL]"
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2; exit 1;;
  esac
done

echo "Starting health service: module=$MODULE host=$HOST port=$PORT reload=${RELOAD:-disabled}"
exec uv run uvicorn ${MODULE} --host "$HOST" --port "$PORT" --log-level "$LOG_LEVEL" ${RELOAD:+--reload}

