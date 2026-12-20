# SmartGrid 3D — Sun-Tracking Solar & Wind Microgrid Digital Twin

![Python](https://img.shields.io/badge/Python-3.12%20%7C%203.13-3776AB?logo=python&logoColor=white)
![Engine](https://img.shields.io/badge/Engine-VPython%20WebGL-00A8E8)
![Course](https://img.shields.io/badge/BS%20CS%20(5th%20Sem)-HCI%20%26%20Computer%20Graphics-6C63FF)
![Status](https://img.shields.io/badge/Status-Implemented%20(SmartGrid%203D)-10B981)
![License](https://img.shields.io/badge/License-MIT-10B981)

> **BS Computer Science (5th Semester) — HCI & Computer Graphics Lab**  
> **Author:** Muhammad Faizan Ashraf (`242201089`, `BSCS-5B`) — *Institute of Space Technology*

**SmartGrid 3D** is a dark-mode, interactive 3D smart-city microgrid digital twin built with Python and VPython (WebGL). It demonstrates 3D primitives, parametric orbital motion, vector-aligned solar tracking, rotational turbine kinematics, dynamic bar scaling, and accessible human-in-the-loop fault recovery—while serving as **Phase 1** of a scalable Final Year Project (FYP) for Machine Learning energy forecasting and IoT smart-meter integration.

---

## 1. Key Features

* **Dark-Mode 3D Microgrid Scene (`environment.py`):** Smart-city buildings with dynamic day/night `emissive` windows, battery substation, and clickable power transmission lines.
* **Articulated 3D Energy Assets (`entities.py`):** Orbiting emissive Sun (`sphere` + `distant_light`), dual-axis tracking solar panel arrays, 3-blade wind turbines, and 3D energy meter `cylinder`s.
* **Real-Time 3D Kinematics (`kinematics.py`):** Parametric Sun orbit $(x = R\cos\theta, y = R\sin\theta)$, vector-aligned panel tilt, Z-axis rotor spin proportional to wind speed, microgrid energy balance, and Battery SoC %.
* **Interactive HCI Controls (`hci_ui.py`):**
  * **Sliders:** Time-of-Day (`0–24h`), Wind Speed (`0–25 m/s`), City Load (`20–150 kW`).
  * **4 Camera Presets:** `City Overview`, `Solar Array Close-Up`, `Turbine Ridge View`, `Top Grid Map`.
  * **1-Click Recovery:** `Reset All` button restores defaults and clears active faults.
  * **Direct 3D Fault Injection:** Click any transmission line or substation in 3D space to toggle a fault and trigger battery backup rerouting.
* **Dual-Coded Accessibility HUD (`telemetry.py`):** Real-time `wtext` telemetry pairing high-contrast colors with explicit text states (`[NORMAL OPERATION]` vs. `[FAULT DETECTED — BATTERY BACKUP ACTIVE]`).
* **Browser City Engineer (`index.html`):** Third-person fault-repair shift with live solar, wind, city-demand, and battery telemetry; visible transmission links; keyboard controls; and touch controls on narrow screens.

---

## 2. Project Structure

```text
hci-3d-graphics-lab/
├── main.py              # Entry point, rate(60) simulation loop
├── environment.py       # Dark-mode cityscape, substation, clickable power lines
├── entities.py          # Sun, solar panels, wind turbines, 3D energy meters
├── kinematics.py        # Sun orbit, solar tracking, turbine spin, energy balance
├── hci_ui.py            # Sliders, 4 camera presets, Reset, 3D click fault handler
├── index.html           # Browser-based city engineer and grid-flow simulation
├── telemetry.py         # Real-time wtext HUD & dual-coded accessibility alerts
├── requirements.txt     # Python dependencies (pinned for Python 3.13)
└── docs/
    ├── proposal.md      # Architecture decision brief & compliance checklist
    └── usability_log.md # Peer usability test metrics & HCI heuristic log
```

---

## 3. Local Setup & Run

```powershell
git clone https://github.com/Faizan-15/hci-3d-graphics-lab.git
cd hci-3d-graphics-lab

python -m venv .venv
.\.venv\Scripts\Activate.ps1

pip install -r requirements.txt
python main.py
```

## 4. Browser Demo

The browser version uses Three.js as an ES module. From the project root, start a local server:

```powershell
python -m http.server 8000
```

Then open `http://localhost:8000`. Start a shift, adjust wind speed and city demand in the live grid panel, and repair faults by following the radar markers. Use `W/A/S/D` or the arrow keys to move, `Shift` to sprint, `Space` to jump, and `E` to repair. Touch movement and action buttons appear on narrow screens.

The browser loads Three.js from unpkg, so an internet connection is needed for the 3D module.

---

## License

This project is licensed under the [MIT License](LICENSE).

