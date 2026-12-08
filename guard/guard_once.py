
#!/usr/bin/env python3

import psutil
import time
import hashlib
import json
import re

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
LOG = DATA / "alerts.log"
STATE = DATA / "guard_state.json"

DATA.mkdir(exist_ok=True)

now = time.time()
events = []

# Load previous state
old = {}

if STATE.exists():
    try:
        old = json.loads(STATE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        old = {}


# 1. Monitor overall CPU usage
cpu_usage = psutil.cpu_percent(interval=1)

if cpu_usage >= 80:
    events.append((
        "WARNING",
        f"High system CPU usage: {cpu_usage:.1f}%"
    ))


# 2. Monitor memory usage
memory_usage = psutil.virtual_memory().percent

if memory_usage >= 90:
    events.append((
        "WARNING",
        f"High memory usage: {memory_usage:.1f}%"
    ))


# 3. Monitor processes with high CPU usage
for proc in psutil.process_iter(
    ["pid", "name", "cpu_percent"]
):
    try:
        info = proc.info
        process_cpu = info.get("cpu_percent") or 0

        if process_cpu >= 80:
            events.append((
                "WARNING",
                f"High CPU process: {info.get('name')} "
                f"(PID {info['pid']}) using {process_cpu:.1f}% CPU"
            ))

    except (psutil.NoSuchProcess, psutil.AccessDenied):
        continue


# 4. Detect new listening ports
try:
    connections = psutil.net_connections(kind="inet")

    ports = sorted({
        f"{c.laddr.ip}:{c.laddr.port}"
        for c in connections
        if c.status == psutil.CONN_LISTEN and c.laddr
    })

    if old.get("ports") is not None:
        added = sorted(set(ports) - set(old.get("ports", [])))

        if added:
            events.append((
                "WARNING",
                "New listening port(s): " + ", ".join(added)
            ))

    saved_ports = ports

except psutil.AccessDenied:
    saved_ports = old.get("ports", [])
    events.append((
        "WARNING",
        "Permission denied while inspecting listening ports."
    ))

except OSError:
    saved_ports = old.get("ports", [])


# 5. Detect failed login attempts on Linux
for log_path in ["/var/log/auth.log", "/var/log/secure"]:

    path = Path(log_path)

    if path.is_file():

        try:
            lines = path.read_text(
                errors="ignore"
            ).splitlines()[-250:]

            failed = [
                line for line in lines
                if re.search(
                    r"failed password|authentication failure",
                    line,
                    re.I
                )
            ]

            if failed:
                events.append((
                    "WARNING",
                    f"Failed-login messages found: {len(failed)}"
                ))

            break

        except (PermissionError, OSError):
            pass


# 6. Monitor important project files
watch = [
    ROOT / "README.md",
    ROOT / "DESIGN.md",
    ROOT / "collector" / "collector.sh",
    ROOT / "brain" / "brain.sh",
    ROOT / "guard" / "guard.sh",
    ROOT / "guard" / "guard_once.py",
    ROOT / "sleep" / "sleep.sh",
    ROOT / "web" / "app.js",
    ROOT / "evidence" / "decisions.md",
]

hashes = {}

for file in watch:

    if file.exists():
        try:
            hashes[str(file.relative_to(ROOT))] = hashlib.sha256(
                file.read_bytes()
            ).hexdigest()
        except OSError:
            continue


if old.get("hashes") and old["hashes"] != hashes:

    events.append((
        "WARNING",
        "A monitored project file changed (SHA-256 integrity check)."
    ))


# 7. Avoid repeating the same alert every 5 minutes
last_alerts = old.get("last_alerts", {})
new_last_alerts = dict(last_alerts)

with LOG.open("a", encoding="utf-8") as log_file:

    for level, message in events:

        previous = last_alerts.get(message, 0)

        if now - previous >= 300:

            timestamp = time.strftime(
                "%Y-%m-%d %H:%M:%S"
            )

            log_file.write(
                f"{timestamp} {level} {message}\n"
            )

            new_last_alerts[message] = now


# 8. Save current state
STATE.write_text(
    json.dumps({
        "ports": saved_ports,
        "hashes": hashes,
        "timestamp": now,
        "last_alerts": new_last_alerts
    }, indent=2),
    encoding="utf-8"
)

print("Guard scan completed!")
print("CPU usage:", cpu_usage, "%")
print("Memory usage:", memory_usage, "%")
print("Listening ports:", len(saved_ports))
print("Alerts detected:", len(events))
print("Guard state saved successfully!")
