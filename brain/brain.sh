#!/usr/bin/env bash
# Brain: predict from the recorded history every 30 seconds.
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; cd "$ROOT"
while true; do python3 brain/brain_once.py || echo "Brain error at $(date -Is)" >> data/errors.log; sleep 30; done
