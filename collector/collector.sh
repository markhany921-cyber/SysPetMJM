#!/usr/bin/env bash
# Sensors: collect a real system sample every 10 seconds.
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
while true; do
  python3 collector/collect_once.py || echo "Collector error at $(date -Is)" >> data/errors.log
  sleep 10
done
