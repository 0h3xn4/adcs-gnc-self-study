#!/bin/bash
# Run a command in one of 2 render slots (waits until a slot is free).
# Usage: renderslot.sh <command> [args...]
L=/tmp/claude-0/s/726632984937/scratchpad/locks; mkdir -p "$L"
while true; do
  for s in 1 2; do
    exec 9>"$L/slot$s"
    if flock -n 9; then "$@"; rc=$?; flock -u 9; exit $rc; fi
    exec 9>&-
  done
  sleep 20
done
