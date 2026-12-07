
#!/usr/bin/env bash

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

PYTHON=".venv/Scripts/python.exe"

if [ ! -f "$PYTHON" ]; then
    PYTHON="python"
fi

while true; do
    "$PYTHON" collector/collect_once.py || echo "Collector error at $(date -Is)" >> data/errors.log
    sleep 10
done
