# SysPet Design

- Log format: CSV with timestamp, CPU, memory, disk, network RX/TX, load, process count and temperature where available.
- Starter thresholds (must be validated against your team's stress diary): tired CPU >=70% or load >=2; hungry free disk <10%; feverish temperature >=80°C; sleeping CPU <10% and load <0.5 for 3 minutes; scared on a Guard Dog warning; worried when Brain history predicts trouble.
- Brain: moving average over recent samples plus a simple CPU trend; prediction horizon 30 minutes.
- Extra VM metric: process count and load when physical temperature sensors are unavailable.
- Personality: friendly, expressive 3D companion. Every mood has a distinct label and sentence.
- Report: `/report` shows a styled current snapshot. The CSV preserves measurement history for the last-hour analysis.
