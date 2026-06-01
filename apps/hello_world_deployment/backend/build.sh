#!/usr/bin/env bash
source ./util.sh

info_message "Installing Requirements"

if ! uv sync; then
  fail_message "Installing dependencies failed"
  exit 1
fi
#
#info_message "Checking unused steps"
#output=$(uv run behave -f steps.usage --dry-run features/)
#unused_steps=$(echo "$output" | grep -A 1000 "UNUSED STEP DEFINITIONS")
#
#if [ -n "$unused_steps" ]; then
#  echo "There are some unused step definitions:"
#  echo "$unused_steps"
#  exit 1
#fi

info_message "Running Unit Tests"
if ! uv run pytest; then
  fail_message "One or more unit tests failed"
  # TODO exit 1 when we add unit tests
  #exit 1
fi
#
#info_message "Running System Tests"
#if ! uv run behave --logging-clear-handlers --format progress; then
#  fail_message "One or more system tests failed"
#  exit 1
#fi

success_message "Build Done!"
chmod +x run_server.sh
./run_server.sh