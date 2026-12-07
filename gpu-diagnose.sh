#!/usr/bin/env bash
set +e
echo '=== SysPet GPU diagnostics ==='
echo "Kernel: $(uname -r)"
echo
echo '--- PCI display adapters ---'
if command -v lspci >/dev/null 2>&1; then lspci -nnk | grep -A3 -Ei 'VGA compatible|3D controller|Display controller'; else echo 'lspci missing (install: sudo apt install pciutils)'; fi
echo
echo '--- DRM devices ---'
ls -l /dev/dri 2>&1
echo
echo '--- NVIDIA ---'
if command -v nvidia-smi >/dev/null 2>&1; then nvidia-smi; else echo 'nvidia-smi unavailable'; fi
echo
echo '--- Intel GPU tools ---'
if command -v intel_gpu_top >/dev/null 2>&1; then echo 'intel_gpu_top installed'; else echo 'intel_gpu_top unavailable (optional: sudo apt install intel-gpu-tools)'; fi
echo
echo '--- SysPet collector result ---'
python3 collector/collect_once.py
python3 - <<'PY'
import json
from pathlib import Path
p=Path('data/current.json')
if p.exists():
 d=json.loads(p.read_text())
 for k in ('gpu_detected','gpu_name','gpu_vendor','gpu_utilization','gpu_memory_used_mb','gpu_memory_total_mb','gpu_temperature','gpu_source','gpu_note'):
  print(f'{k}: {d.get(k)}')
PY
