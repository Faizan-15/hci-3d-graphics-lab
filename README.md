# SmartGrid 3D — Open-World Solar & Microgrid Game

![Python](https://img.shields.io/badge/Python-3.12%20%7C%203.13-3776AB?logo=python&logoColor=white)
![Engine](https://img.shields.io/badge/Engine-Ursina%20%2F%20Panda3D-00A8E8)
![Course](https://img.shields.io/badge/BS%20CS%20(5th%20Sem)-HCI%20%26%20Computer%20Graphics-6C63FF)
![License](https://img.shields.io/badge/License-MIT-10B981)

> **BS Computer Science (5th Semester) — HCI & Computer Graphics Lab**  
> **Author:** Muhammad Faizan Ashraf (`242201089`, `BSCS-5B`) — *Institute of Space Technology*

**SmartGrid 3D** is an interactive city and microgrid learning game. The current open-world game uses Python, Ursina, and Panda3D. Walk or drive through the city, operate a synchronized solar tracking array, manage simulated energy demand, and repair faults before the mission grid loses stability.

The repository also retains an earlier VPython digital-twin prototype, launched separately with `main.py`.

## Current game features

- **Two play modes:** a 60-second repair mission and untimed Free Explore.
- **Walk and drive:** move on foot, enter the service car, drive through moving traffic, then exit to repair faults.
- **Solar learning:** compare the moving array with a fixed-angle reference; switch between automatic and manual tracking and adjust azimuth and tilt near the array.
- **City microgrid:** watch simulated solar and wind supply, city demand, battery charge, and household solar, battery, and grid import.
- **Day and night:** the Sun moves through a day cycle; the scene, windows, streetlights, and shadows respond to the time of day.
- **Repair mission:** active grid-station faults reduce stability; clearing them lets stability recover, and repairs earn score. The mission HUD shows stability, active faults, city load and supply, power balance, battery, and household load statistics.
- **Controls guide:** use the on-screen **HELP [F1]** button or press `F1` to open the full guide. `Esc` closes it.

## Controls

| Action | Controls | Notes |
| --- | --- | --- |
| Start from the menu | `Enter` or `Space` | Starts the timed mission. Use the menu buttons to choose Free Explore. |
| Walk | `WASD` or arrow keys | Hold `Shift` to sprint. Press `Space` to jump while on foot. |
| Interact | `E` | Repair a nearby fault, or enter/exit the service car when close to it. |
| Drive | `W` / `S`, `A` / `D` | Accelerate, brake/reverse, and steer. `Space` is the handbrake while driving. |
| Solar tracking | `M`, `Z` / `X`, `C` / `V` | Stand near the array. `M` switches auto/manual; adjust azimuth and tilt in manual mode. |
| Fault controls | `G`, `F`, `E` | `G` injects a solar fault; `F` injects a grid fault; use `E` near the fault to repair. |
| Energy settings | `U` / `J`, `[` / `]`, `7` / `8` | Adjust wind speed, city load, and household load respectively. |
| Sun and day cycle | `O` / `L`, `T` | Change the Sun time or toggle the automatic cycle. |
| Camera | `1`–`4`, mouse wheel, `+` / `-` | Switch between follow, overview, front, and top-grid views; zoom in or out. |
| Pause and help | `P` or `Esc`; `F1` | `Esc` closes the help guide when it is open. |

## Run the current game

From PowerShell in the repository folder:

```powershell
git clone https://github.com/Faizan-15/hci-3d-graphics-lab.git
cd hci-3d-graphics-lab

python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python smartgrid_ursina.py
```

The main game entry point is `smartgrid_ursina.py`.

## Run the VPython prototype

The earlier digital-twin prototype remains available as `main.py` and uses the VPython packages in the same requirements file:

```powershell
python main.py
```

## Project structure

```text
hci-3d-graphics-lab/
├── smartgrid_ursina.py  # Current open-world city and microgrid game
├── main.py              # Earlier VPython digital-twin prototype
├── environment.py       # Prototype cityscape and substation
├── entities.py          # Prototype solar, wind, and energy assets
├── kinematics.py        # Prototype Sun, tracker, turbine, and energy models
├── hci_ui.py            # Prototype sliders, camera presets, and fault controls
├── telemetry.py         # Prototype telemetry HUD
├── requirements.txt     # Ursina and VPython dependencies
└── docs/                # Proposal and usability notes
```

## License

This project is licensed under the [MIT License](LICENSE).
