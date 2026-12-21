#!/usr/bin/env bash
set -euo pipefail

# Top-level backend build script.
# Calls each microservice's own build.sh (health, resources, load).

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SERVICES=("health" "resources" "load")

usage() {
  cat <<EOF
Usage: $(basename "$0") [all|health|resources|load] [options]

If no argument is provided or 'all' is used, all microservice build.sh scripts
will be executed. You can also pass one or more service names to build only
those services.

Examples:
  ./build.sh           # build all services
  ./build.sh all
  ./build.sh health resources
EOF
  exit 1
}

if [ $# -eq 0 ] || [ "$1" = "all" ]; then
  targets=("${SERVICES[@]}")
else
  targets=()
  for arg in "$@"; do
    case "$arg" in
      health|resources|load)
        targets+=("$arg")
        ;;
      -h|--help)
        usage
        ;;
      *)
        echo "Unknown target: $arg"
        usage
        ;;
    esac
  done
fi

for svc in "${targets[@]}"; do
  script="$ROOT_DIR/$svc/build.sh"
  if [ ! -f "$script" ]; then
    echo "ERROR: build script not found for service '$svc' at: $script"
    exit 2
  fi
  if [ ! -x "$script" ]; then
    echo "Making $script executable"
    chmod +x "$script"
  fi

  echo "\n==== Building service: $svc ===="
  (cd "$ROOT_DIR/$svc" && ./build.sh)
done

echo "\nAll requested builds finished."

