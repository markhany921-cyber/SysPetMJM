#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"
if ! command -v python3 >/dev/null 2>&1; then echo "Install Python 3: sudo apt install python3 python3-venv python3-pip"; exit 1; fi
if [ ! -d .venv ]; then python3 -m venv .venv; fi
source .venv/bin/activate
python -m pip install -q --upgrade pip
pip install -q -r requirements.txt
mkdir -p data
PIDS=()
cleanup(){ for p in "${PIDS[@]:-}"; do kill "$p" 2>/dev/null || true; done; }
trap cleanup EXIT INT TERM
bash collector/collector.sh & PIDS+=("$!")
bash brain/brain.sh & PIDS+=("$!")
bash sleep/sleep.sh & PIDS+=("$!")
bash guard/guard.sh & PIDS+=("$!")
echo "🐾 SysPet started: http://127.0.0.1:8765"
echo "Keep this terminal open. Press Ctrl+C to stop all services."
python app.py
