#!/usr/bin/env bash
# Guard Dog: defensive checks on this computer every 30 seconds.
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; cd "$ROOT"
while true; do python3 guard/guard_once.py || echo "Guard error at $(date -Is)" >> data/errors.log; sleep 30; done
