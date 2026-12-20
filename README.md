# SmartGrid 3D — Sun-Tracking Solar & Wind Microgrid Digital Twin

![Python](https://img.shields.io/badge/Python-3.12%20%7C%203.13-3776AB?logo=python&logoColor=white)
![Engine](https://img.shields.io/badge/Engine-VPython%20WebGL-00A8E8)
![Course](https://img.shields.io/badge/BS%20CS%20(5th%20Sem)-HCI%20%26%20Computer%20Graphics-6C63FF)
![License](https://img.shields.io/badge/License-MIT-10B981)

> **BS Computer Science (5th Semester) — HCI & Computer Graphics Lab**

**SmartGrid 3D** is an interactive 3D smart-city microgrid digital twin built with Python and VPython (WebGL). It demonstrates solar tracking, wind-turbine kinematics, live energy accounting, fault injection and recovery, and a keyboard-controlled maintenance drone.

## Features

- **3D environment:** Smart-city buildings, substation, transmission lines, and dynamic day/night lighting.
- **Renewable generation:** Orbiting Sun, sun-facing solar panels, and wind-speed-driven turbine rotation.
- **Energy model:** Solar and wind generation, city demand, net power, and bounded battery state of charge.
- **HCI controls:** Time, wind and load sliders; camera presets; scenario shortcuts; reset and battery-boost actions.
- **Fault interaction:** Click transmission assets to inject/clear faults, then repair nearby faults with the drone.
- **Drone gameplay:** WASD/arrow movement, Q/E altitude, Shift turbo, collectibles, hazards, and live telemetry.
- **Testable numerical core:** Energy calculations live in a pure-Python module, separate from VPython rendering.

## Project structure

```text
├── main.py                  # VPython application and simulation loop
├── environment.py           # City scene, substation, transmission lines
├── entities.py              # Sun, panels, turbines, drone, meters and game objects
├── kinematics.py            # 3D animation and rendering updates
├── energy_model.py          # UI-independent microgrid energy calculations
├── hci_ui.py                # Controls, scenarios, camera and input handlers
├── telemetry.py             # Live status and energy HUD
├── tests/
│   └── test_energy_model.py # Numerical model unit tests
├── requirements.txt
└── docs/
```

## Setup and run (Windows PowerShell)

```powershell
git clone https://github.com/Faizan-15/hci-3d-graphics-lab.git
cd hci-3d-graphics-lab

python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python main.py
```

## Run the tests

The energy-model tests do not need VPython or a running 3D window:

```powershell
python -m unittest discover -s tests -v
```

## Controls

| Input | Action |
| --- | --- |
| W / S / A / D or Arrow keys | Move the maintenance drone |
| Q / E | Ascend / descend |
| Shift | Turbo boost (uses drone energy) |
| Space | Repair a nearby fault |
| Click a transmission line | Toggle its fault state |

Use the on-screen sliders and buttons to change time of day, wind speed, city load, camera view, and simulation scenarios.

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE).
