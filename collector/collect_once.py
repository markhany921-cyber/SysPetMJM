#!/usr/bin/env python3

import psutil
import json
import time
import csv
import shutil
import glob
import subprocess
import re

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
DATA.mkdir(exist_ok=True)

HISTORY = DATA / 'history.csv'
CURRENT = DATA / 'current.json'


def temperature():
    try:
        groups = psutil.sensors_temperatures()
        vals = [
            x.current
            for group in groups.values()
            for x in group
            if x.current is not None and -10 < x.current < 150
        ]

        if vals:
            return round(max(vals), 1), 'psutil'

    except Exception:
        pass

    vals = []

    for p in glob.glob('/sys/class/thermal/thermal_zone*/temp'):
        try:
            n = float(Path(p).read_text().strip())
            n = n / 1000 if n > 1000 else n

            if -10 < n < 150:
                vals.append(n)

        except Exception:
            pass

    if vals:
        return round(max(vals), 1), 'thermal_zone'

    if shutil.which('sensors'):
        try:
            out = subprocess.check_output(
                ['sensors'],
                text=True,
                timeout=2,
                stderr=subprocess.DEVNULL
            )

            vals = [
                float(x)
                for x in re.findall(r'([+-]?\d+(?:\.\d+)?)°C', out)
                if -10 < float(x) < 150
            ]

            if vals:
                return round(max(vals), 1), 'lm-sensors'

        except Exception:
            pass

    return None, 'unavailable'


def gpu_info():
    """
    Detect VMware virtual GPU only.
    Physical Intel, AMD and NVIDIA GPUs are intentionally ignored.
    """

    result = {
        'gpu_detected': False,
        'gpu_name': None,
        'gpu_vendor': None,
        'gpu_utilization': None,
        'gpu_memory_used_mb': None,
        'gpu_memory_total_mb': None,
        'gpu_temperature': None,
        'gpu_source': 'none',
        'gpu_note': 'VMware virtual GPU not detected'
    }

    # Detect VMware GPU through PCI information
    if shutil.which('lspci'):
        try:
            lines = subprocess.check_output(
                ['lspci', '-nn'],
                text=True,
                stderr=subprocess.DEVNULL,
                timeout=3
            ).splitlines()

            for line in lines:

                is_display = re.search(
                    r'VGA compatible controller|3D controller|Display controller',
                    line,
                    re.I
                )

                is_vmware = re.search(
                    r'VMware|SVGA|15ad:',
                    line,
                    re.I
                )

                if is_display and is_vmware:

                    name = line.split(': ', 1)[-1]

                    result.update({
                        'gpu_detected': True,
                        'gpu_name': name,
                        'gpu_vendor': 'VMware',
                        'gpu_source': 'lspci',
                        'gpu_note': (
                            'VMware virtual GPU detected; '
                            'live utilization telemetry is unavailable'
                        )
                    })

                    return result

        except Exception:
            pass

    # Fallback: detect VMware virtual GPU through Linux DRM
    for card in sorted(glob.glob('/sys/class/drm/card[0-9]*')):

        dev = Path(card) / 'device'

        try:
            vendor_id = (dev / 'vendor').read_text().strip().lower()

        except Exception:
            continue

        # VMware PCI vendor ID only
        if vendor_id != '0x15ad':
            continue

        name = 'VMware SVGA II Adapter'

        if shutil.which('lspci'):
            try:
                uevent = (dev / 'uevent').read_text()
                match = re.search(r'PCI_SLOT_NAME=(\S+)', uevent)

                if match:
                    line = subprocess.check_output(
                        ['lspci', '-s', match.group(1)],
                        text=True,
                        stderr=subprocess.DEVNULL,
                        timeout=2
                    ).strip()

                    if ': ' in line:
                        name = line.split(': ', 1)[1]

            except Exception:
                pass

        result.update({
            'gpu_detected': True,
            'gpu_name': name,
            'gpu_vendor': 'VMware',
            'gpu_source': 'linux-drm/sysfs',
            'gpu_note': (
                'VMware virtual GPU detected; '
                'live utilization telemetry is unavailable'
            )
        })

        return result

    return result


def once():

    cpu = psutil.cpu_percent(interval=0.3)
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage('/')

    temp, ts = temperature()

    net = psutil.net_io_counters()

    load = (
        psutil.getloadavg()[0]
        if hasattr(psutil, 'getloadavg')
        else 0
    )

    gpu = gpu_info()

    data = {
        'timestamp': time.time(),

        'cpu': round(cpu, 1),
        'cpu_percent': round(cpu, 1),

        'memory_used': round(mem.percent, 1),
        'memory_percent': round(mem.percent, 1),
        'memory_used_gb': round(mem.used / 1024**3, 2),
        'memory_total_gb': round(mem.total / 1024**3, 2),

        'disk_used': round(disk.percent, 1),
        'disk_percent': round(disk.percent, 1),
        'disk_used_gb': round(disk.used / 1024**3, 1),
        'disk_total_gb': round(disk.total / 1024**3, 1),
        'disk_free_percent': round(100 - disk.percent, 1),

        'temperature': temp,
        'temperature_source': ts,

        'load': round(load, 2),

        'network_rx': net.bytes_recv,
        'network_tx': net.bytes_sent,

        'process_count': len(psutil.pids()),

        'platform': 'Linux / Ubuntu',

        **gpu
    }

    new = not HISTORY.exists()

    with HISTORY.open('a', newline='') as f:

        w = csv.DictWriter(
            f,
            fieldnames=list(data)
        )

        if new:
            w.writeheader()

        w.writerow(data)

    CURRENT.write_text(json.dumps(data))


if __name__ == '__main__':
    once()