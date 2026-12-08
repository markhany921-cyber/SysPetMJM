
#!/usr/bin/env python3

import csv
import json
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
HISTORY = DATA / "history.csv"
OUTPUT = DATA / "sleep.json"

DATA.mkdir(exist_ok=True)

rows = []

# Read the latest 18 measurements
if HISTORY.exists():
    with HISTORY.open(
        newline="",
        encoding="utf-8"
    ) as f:
        rows = list(csv.DictReader(f))[-18:]

# Keep only valid CPU and load measurements
valid_rows = []

for row in rows:
    try:
        cpu = float(row["cpu"])
        load = float(row["load"])

        valid_rows.append({
            "cpu": cpu,
            "load": load
        })

    except (ValueError, TypeError, KeyError):
        continue

# Detect low system activity
sleeping = (
    len(valid_rows) >= 18
    and all(
        row["cpu"] < 10 and row["load"] < 0.5
        for row in valid_rows
    )
)

if sleeping:
    reason = "CPU and load stayed low across 18 valid measurements."
elif len(valid_rows) < 18:
    reason = "Not enough valid measurements to determine system inactivity."
else:
    reason = "System activity detected."

result = {
    "sleeping": sleeping,
    "reason": reason,
    "valid_measurements": len(valid_rows),
    "timestamp": time.time()
}

OUTPUT.write_text(
    json.dumps(result, indent=4),
    encoding="utf-8"
)

print("Sleep analysis completed!")
print("Sleeping:", sleeping)
print("Valid measurements:", len(valid_rows))
print("Reason:", reason)
