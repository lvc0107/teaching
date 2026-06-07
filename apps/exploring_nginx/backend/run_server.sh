#!/usr/bin/env bash
# run_server.sh — Start the Hello Deploy FastAPI application
#
# Used by Dockerfile as the container entrypoint.
# Can also be run locally for development.
#
# Usage:
#   ./run_server.sh              # Development with auto-reload
#   ./run_server.sh --prod       # Production mode (no reload)

set -euo pipefail

# ── Default configuration ────────────────────────────────────────────────
HOST="${UVICORN_HOST:-0.0.0.0}"
PORT="${UVICORN_PORT:-8000}"
LOG_LEVEL="${UVICORN_LOG_LEVEL:-info}"
# Allow overriding the uvicorn module (e.g. main_health:app)
UVICORN_MODULE="${UVICORN_MODULE:-main:app}"
RELOAD="--reload"

# ── Parse arguments ───────────────────────────────────────────────────────
while [[ $# -gt 0 ]]; do
    case "$1" in
        --prod)
            RELOAD=""
            shift
            ;;
        --host)
            HOST="$2"
            shift 2
            ;;
        --port)
            PORT="$2"
            shift 2
            ;;
        --log-level)
            LOG_LEVEL="$2"
            shift 2
            ;;
        -h|--help)
            cat <<EOF
Usage: ./run_server.sh [OPTIONS]

Options:
  --prod         Run without auto-reload (production mode)
  --host HOST    Bind to HOST (default: 0.0.0.0)
  --port PORT    Bind to PORT (default: 8000)
  --log-level L  Set log level: debug|info|warning|error|critical (default: info)
  -h, --help     Show this help message

Environment variables:
  UVICORN_HOST        Override default host
  UVICORN_PORT        Override default port
  UVICORN_LOG_LEVEL   Override default log level
EOF
            exit 0
            ;;
        *)
            echo "Unknown option: $1" >&2
            echo "Run './run_server.sh --help' for usage." >&2
            exit 1
            ;;
    esac
done

# ── Resolve script directory ─────────────────────────────────────────────
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# ── Print startup info ───────────────────────────────────────────────────
echo "🚀 Starting Hello Deploy..."
echo "   Module:  ${UVICORN_MODULE:-main:app}"
echo "   Host:    $HOST"
echo "   Port:    $PORT"
echo "   Reload:  ${RELOAD:-disabled}"
echo "   Log:     $LOG_LEVEL"
echo "   CWD:     $(pwd)"
echo ""

# ── Run uvicorn ──────────────────────────────────────────────────────────
# Use 'exec' so uvicorn becomes PID 1 and receives Docker signals (SIGTERM)
exec uv run uvicorn ${UVICORN_MODULE:-main:app} \
    --host "$HOST" \
    --port "$PORT" \
    --log-level "$LOG_LEVEL" \
    ${RELOAD:+--reload}