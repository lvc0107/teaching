#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

echo "Running Python and browser regression tests..."
docker compose --profile test run --build --rm tests

echo "Running visual regression tests..."
docker compose --profile test run --build --rm visual-tests

echo "Starting the local teaching site..."
docker compose up --build -d structures

echo "Site is available at http://127.0.0.1:8173"