# SmartGrid 3D — Updated Project Proposal

**Project:** Open-World Solar and Microgrid Learning Game
**Course:** BS Computer Science (5th Semester), HCI & Computer Graphics Lab
**Author:** Muhammad Faizan Ashraf (`242201089`, `BSCS-5B`)
**Institute:** Institute of Space Technology, KICSIT Campus, Kahuta
**Original proposal date:** 1 December 2026
**Revision date:** 22 December 2026
**Project status:** Implemented game prototype; evaluation outcomes are not claimed here.

## Abstract

SmartGrid 3D is an interactive city game that lets players explore a simulated renewable-energy microgrid. The current build uses Python, Ursina, and Panda3D. Players can walk or drive a service car, inspect a solar tracking array, manage simulated energy settings, and repair faults. A 60-second mission asks players to keep grid stability up while responding to faults; Free Explore provides an untimed practice mode. The game also compares a moving solar tracker with a fixed-angle reference and displays city supply, demand, battery, tracker, and household power estimates. Its purpose is to make solar orientation and microgrid operation easier to understand through spatial interaction and immediate feedback. It is an educational simulation, not an electrical engineering or utility-control tool.

## Motivation and problem statement

Solar panel orientation affects how directly sunlight reaches a panel. A panel facing closer to the Sun's direction can reduce angle-related losses, while its actual energy yield also depends on weather, shading, equipment, and tracking energy use. This project grew from the author's experience with household solar and grid electricity costs. It turns that practical interest into a visual learning scenario: players can observe a moving tracker, compare it with a fixed-angle reference, and see how modeled generation relates to city and household demand.

Conventional charts can show generation and demand, but they do not place the measurements in the same space as the assets that produce or use energy. SmartGrid 3D connects the visual city, solar array, wind turbines, and grid stations to a lightweight simulated energy model. The project focuses on interaction and learning rather than accurate engineering prediction.

## Aim and objectives

**Aim:** Develop an accessible, third-person 3D game that teaches basic solar tracking, renewable supply, demand, storage, and fault response through an explorable city.

**Objectives:**

1. Build a navigable city scene with roads, buildings, energy assets, lighting, shadows, and moving traffic.
2. Let players walk through the city and drive a service car to reach stations and faults.
3. Animate the Sun and day/night environment so solar output changes with time of day.
4. Control the solar array as a synchronized group in automatic or manual mode, and compare its modeled output with a fixed-angle reference.
5. Simulate wind generation, city demand, a grid battery, and household solar, battery, and grid import.
6. Provide repair interactions and a timed mission in which grid faults affect stability.
7. Present readable in-game telemetry, camera choices, pause controls, and a separate Help guide.

## Scope and gameplay

### Play modes

- **Mission:** A 60-second repair shift. Players respond to grid faults, monitor stability and power statistics, and earn score for repairs. The mission ends when time expires or stability reaches zero.
- **Free Explore:** An untimed mode for learning movement, driving, solar controls, and the energy display without mission pressure.

### Main interactions and simulation

- **Explore and drive:** Move on foot, sprint, jump, enter or exit the service car, and drive among the city assets and traffic.
- **Solar learning:** The array's panels share the same orientation. Automatic tracking follows the Sun; manual mode allows azimuth and tilt adjustments near the array. A fixed-angle reference provides a side-by-side modeled comparison. A cosine-of-angle model estimates relative panel efficiency.
- **Energy settings:** Change wind speed, city load, household load, and Sun time. The day cycle affects scene lighting and modeled solar output.
- **Fault response:** Inject solar or grid faults, travel to the affected asset, and repair it. Grid-station faults reduce mission stability; repairing faults allows stability to recover.
- **Telemetry:** In mission mode, the HUD reports remaining time, score, stability, active faults, city load and supply, net balance, battery charge, tracker efficiency and output, fixed-reference output, and household load, PV, and grid import. Explore mode keeps the main generation, tracker, and household readouts visible.
- **Support and navigation:** A persistent Help button or `F1` opens the control guide. Four camera views and zoom controls help players inspect the city.

### Controls

| Action | Controls |
| --- | --- |
| Start a mode | `Enter` or `Space`; menu buttons select Mission or Free Explore |
| Walk / sprint / jump | `WASD` or arrow keys; hold `Shift`; `Space` to jump on foot |
| Interact / vehicle | `E` near an asset, fault, or service car |
| Drive | `W` / `S` accelerate or brake/reverse; `A` / `D` steer; `Space` handbrake |
| Solar tracker | Near the array: `M` switches mode; `Z` / `X` adjusts azimuth; `C` / `V` adjusts tilt |
| Inject faults | `G` solar fault; `F` grid fault; use `E` at the fault to repair |
| Energy settings | `U` / `J` wind; `[` / `]` city load; `7` / `8` household load |
| Adjust Sun | `O` / `L` changes time; `T` toggles the day cycle |
| Camera / zoom | `1`–`4` selects a view; mouse wheel or `+` / `-` zooms |
| Pause / help | `P` or `Esc` pauses; `F1` or the on-screen Help button opens the guide |

## Functional requirements

| Area | Required behaviour |
| --- | --- |
| City exploration | Support on-foot movement, a drivable service car, traffic, and camera changes. |
| Solar tracking | Provide automatic and manual group tracking, azimuth and tilt controls, and a fixed-angle comparison. |
| Renewable supply | Show simplified solar and wind contributions and how they relate to adjustable demand and battery state. |
| Household view | Show modeled household load, PV contribution, battery support, and grid import; any bill-savings estimate is illustrative. |
| Mission | Track a countdown, score, repairs, active faults, and stability, with a mission-end summary. |
| Faults | Allow faults to be introduced and repaired with visible prompts and state changes. |
| HCI support | Provide an on-screen controls guide, pause/resume, clear labels, and text feedback alongside color cues. |

## Technology and design

The current game entry point is `smartgrid_ursina.py`. It uses Python 3.12 or 3.13 with Ursina, which runs on Panda3D. The repository also retains an earlier VPython prototype in `main.py`; that prototype is separate from the current game's architecture.

The simulation uses a simple frame update to move the Sun, update lighting, animate turbines and traffic, compute approximate power values, and refresh the HUD. Solar output is estimated from time-of-day and panel angle. City supply combines modeled solar and wind output; the difference between supply and load influences the simulated battery state. Household readings use a simplified PV, load, and battery balance. These values support comparison and learning and are not calibrated predictions.

The HCI design uses contextual prompts near interactive assets, immediate response to controls, explicit text for faults, a Help guide available during gameplay, and multiple camera views. The game combines color and wording so critical status is not communicated by color alone. Readability and task completion should be evaluated with users; this document does not report such results.

## Evaluation plan

Evaluation should verify the following on the target computer:

1. Mission and Free Explore start correctly; pause, resume, restart, and return-to-menu actions work.
2. Walking, driving, interaction prompts, and all listed controls behave as described.
3. Automatic tracking updates the synchronized array; manual angle changes affect the modeled output; the fixed-angle reference remains available for comparison.
4. Changes to Sun time, wind speed, and loads update the corresponding scene and telemetry values.
5. Injected faults can be found and repaired, and grid faults affect stability as intended.
6. The mission HUD and end screen show the correct current state. Rendering performance should be measured and recorded rather than assumed.
7. A small usability session with classmates can identify unclear controls, visibility problems, and whether a first-time player can complete a basic repair task without instruction.

No FPS target, usability result, or engineering accuracy result is asserted in this proposal.

## Limitations and future direction

The current game uses illustrative capacities, a simplified angle-efficiency calculation, and simplified supply, demand, and storage rules. It does not connect to household hardware, WAPDA, utility systems, live weather, or IoT meters. It must not be used to size equipment, forecast an actual bill, or operate electrical infrastructure.

Possible future work includes scenario saving, instructor-led exercises, configurable site layouts, import and export of simulation data, validated solar and storage models, weather inputs, and optional IoT or historical-data views. Training and pre-sales visualization are plausible future uses after the model and user experience are evaluated; they are not current deployed capabilities.

## Conclusion

SmartGrid 3D has developed from a proposed VPython microgrid visualization into an interactive Ursina/Panda3D city game. Its current scope connects third-person exploration and repair tasks with a solar tracking comparison and live simulated grid and household statistics. The updated proposal records the implemented direction and sets out an evaluation plan while keeping the limits of the simplified model clear.
