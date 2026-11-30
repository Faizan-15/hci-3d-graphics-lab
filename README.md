# HCI & Computer Graphics — 3D Interactive Digital Twin Lab

![Python](https://img.shields.io/badge/Python-3.12%20%7C%203.13-3776AB?logo=python&logoColor=white)
![Engine](https://img.shields.io/badge/Engine-VPython%20WebGL-00A8E8)
![Course](https://img.shields.io/badge/BS%20CS%20(5th%20Sem)-HCI%20%26%20Computer%20Graphics-6C63FF)
![Status](https://img.shields.io/badge/Phase-0%20%E2%80%94%20Architecture%20Review-F59E0B)
![License](https://img.shields.io/badge/License-MIT-10B981)

> **Phase 0 Repository Initialization** — Clean architectural foundation for a dark-mode, interactive 3D VPython WebGL system engineered for **Human-Computer Interaction (HCI) ergonomics**, **real-time 3D transformations**, and **Phase 1 scalability into a Final Year Project (FYP)**.

---

## 1. Strategic Objectives

* **Immediate Academic Milestone (Nov 30 – Dec 14, 2026):** Deliver a responsive, `rate(60)` interactive 3D WebGL application built strictly with syllabus-covered 3D primitives (`box`, `sphere`, `cylinder`, `pyramid`, `ring`), hierarchical transformations, multi-view camera presets, accessibility cues, and error-prevention safeguards.
* **Long-Term FYP Foundation (7th / 8th Semester):** Decouple 3D kinematics and state telemetry from the rendering layer so the simulation serves as **Phase 1 (3D Digital Twin & UX Engine)** for future Computer Vision (OpenCV / YOLOv8), Machine Learning / RL, or IoT hardware integration.

---

## 2. Candidate Architectures (Pending Final Topic Lock-In)

The final project track is scheduled for lock-in on **December 1, 2026**:

| Option | Codename | Core Domain | Key 3D Graphics & HCI Highlights | FYP Expansion Path |
| :--- | :--- | :--- | :--- | :--- |
| **Option A** | **AeroTwin 3D** | Quadcopter Flight & LiDAR Obstacle Simulator | 6-DOF drone rig, spinning rotor pivots, dynamic Cyan/Amber/Red LiDAR ray-box scaling, FPV Nose Cam, click-to-fly helipads, collision override | OpenCV depth/optical-flow, RL pathfinding, MAVLink / ESP32 telemetry |
| **Option B** | **RoboSort 3D** | 4-DOF Robotic Arm & Conveyor Workcell | Hierarchical 4-DOF forward/inverse kinematics, actuating 2-finger gripper, conveyor object pool, shape+color dual-coded sorting, joint safety limits | Overhead webcam + YOLOv8 object classification + Arduino/ESP32 servo arm |
| **Option C** | **SmartGrid 3D** | Sun-Tracking Solar & Wind Microgrid Twin | Orbital Sun lighting, vector-aligned solar panels, turbine rotation, fault injection & battery rerouting | ML irradiance/load forecasting + live IoT smart-meter dashboard |

---

## 3. Planned Modular Architecture

Once the topic is locked, implementation will follow a strict separation of concerns:

```text
hci-3d-graphics-lab/
├── main.py              # Entry point, VPython scene setup, rate(60) loop, state machine
├── environment.py       # Static dark-mode 3D scene geometry, lighting, coordinate reference
├── entities.py          # Articulated 3D models built from VPython primitives
├── kinematics.py        # 3D transforms (pivot rotations, translations, ray/IK math)
├── hci_ui.py            # VPython widgets, sliders, camera presets, click/key handlers
├── telemetry.py         # Real-time wtext HUD, dual-coded accessibility & safety alerts
├── requirements.txt     # Python dependencies
└── docs/
    ├── proposal.md      # Architecture decision brief & instructor sign-off record
    └── usability_log.md # Peer usability test metrics & HCI heuristic justification
```

---

## 4. 14-Day Execution Roadmap

| Sprint | Dates | Milestone | Status |
| :--- | :--- | :--- | :--- |
| **Sprint 0** | Nov 30 | Repository scaffolding, architecture evaluation, environment check | Completed |
| **Sprint 1** | Dec 1 | Final topic lock-in, instructor sign-off, dark-mode base 3D scene | Upcoming |
| **Sprint 2** | Dec 2 – Dec 4 | Core 3D kinematics engine & `rate(60)` motion verification | Planned |
| **Sprint 3** | Dec 5 – Dec 7 | HCI controls, 3D click interactions, 4 camera presets, Reset | Planned |
| **Sprint 4** | Dec 8 – Dec 9 | Safety bounds, error-prevention overrides, dual-coded telemetry | Planned |
| **Sprint 5** | Dec 10 – Dec 11 | Peer usability testing (3–4 participants) & UI refinement | Planned |
| **Sprint 6** | Dec 12 – Dec 14 | Final lab documentation, FYP roadmap & 3-minute live demo prep | Planned |

---

## 5. Local Environment Setup

> **Python Compatibility Note:** Standard local `vpython` (7.x) targets Python up to **3.12**. If running Python **3.13** locally encounters WebSocket/packaging issues (`autobahn`/`setuptools`), use a Python 3.12 virtual environment.

```bash
git clone https://github.com/Faizan-15/hci-3d-graphics-lab.git
cd hci-3d-graphics-lab

python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1

pip install -r requirements.txt
```

---

## License

This project is licensed under the [MIT License](LICENSE).
