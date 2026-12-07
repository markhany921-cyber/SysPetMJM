#!/usr/bin/env bash
# Sleep detector: checks whether the machine has stayed idle for about 3 minutes.
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; cd "$ROOT"
while true; do python3 sleep/sleep_once.py || echo "Sleep detector error at $(date -Is)" >> data/errors.log; sleep 10; done
