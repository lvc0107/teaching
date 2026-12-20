#!/usr/bin/env bash
set -euo pipefail

IMAGE=${1:-hello-backend-health:latest}
docker build -t "$IMAGE" -f Dockerfile .
echo "Built $IMAGE"

