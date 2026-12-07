# SysPet — 3D Standalone (No Docker)

This is the original SysPet 3D dashboard adapted to run directly on Ubuntu/Linux without Docker or Docker Compose.

## Run in VS Code
Open this folder in VS Code, open Terminal, then run:

```bash
chmod +x run.sh collector/collector.sh brain/brain.sh sleep/sleep.sh guard/guard.sh
./run.sh
```

Open Firefox: **http://127.0.0.1:8765**

Keep the terminal open. Press `Ctrl+C` to stop the web server and all four background loops.

## Five work areas
- **Sensors / Collector:** Bash loop invokes Python/psutil to record CPU, RAM, disk, network, load, process count, available temperature, and GPU detection/telemetry (NVIDIA, AMD and Intel where exposed by Linux) into `data/history.csv` and `data/current.json`.
- **Sleep:** Bash loop checks for low CPU and load across approximately 3 minutes.
- **Face:** Original procedural Three.js 3D pet UI with seven assignment moods.
- **Brain:** Bash loop runs a moving-average/trend prediction based on the latest measurements, with a 30-minute horizon.
- **Guard Dog:** Bash loop checks listening-port changes, high-CPU processes, readable failed-login logs and SHA-256 changes to monitored project files.

## Seven moods from the assignment
Happy, Tired, Hungry, Feverish, Scared, Worried and Sleeping. The dashboard uses the same original 3D character style and animates the pet according to the current mood.

## Temperature and permissions
Temperature may be unavailable in a virtual machine. The project displays it as unavailable rather than pretending it is zero. Some security checks (especially other users' processes, network connections and auth logs) may require permissions or may be restricted by the Linux environment. Run only on a computer you own or are authorized to monitor.

## Evidence and customization
- `data/history.csv` contains actual local measurements.
- `data/alerts.log` contains detected events.
- `DESIGN.md` records starter thresholds and design choices.
- `evidence/stress-diary/` is a template; add your own experiments, screenshots and matching history lines.
- Record actual AI assistance in `AI_LOG.md`.

## Academic note
The supplied course PDF explicitly lists Docker Compose as a minimum-version requirement. This standalone edition intentionally removes Docker at your request, so confirm with your TA whether a no-Docker submission is accepted.

## Team ownership
Write the real names of the five members beside Sensors, Sleep, Face, Brain and Guard Dog before submission.


## GPU detection and troubleshooting
The collector checks NVIDIA (`nvidia-smi`), Intel/AMD Linux DRM sysfs metrics, and PCI display-adapter information (`lspci`). The dashboard distinguishes a detected GPU from live utilization telemetry.

Run from the project folder:
```bash
./gpu-diagnose.sh
```

On Ubuntu, install detection utilities if needed:
```bash
sudo apt update
sudo apt install pciutils mesa-utils intel-gpu-tools
```
For NVIDIA, install the correct Ubuntu NVIDIA driver for the actual GPU and reboot; `nvidia-smi` must work before SysPet can read NVIDIA utilization, memory and temperature.

**Virtual machine limitation:** if Ubuntu is running inside VirtualBox/VMware and `/dev/dri` exposes only a virtual display adapter, the guest cannot read the host Intel/NVIDIA/AMD GPU's full hardware telemetry. 3D acceleration in VM settings does not automatically provide full GPU passthrough. Run Ubuntu on the host (or configure supported PCI/GPU passthrough) for real hardware telemetry.
