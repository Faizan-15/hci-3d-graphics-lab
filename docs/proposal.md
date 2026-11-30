# Project Proposal & Architecture Decision Record

- **Course:** BS Computer Science (5th Semester) — HCI & Computer Graphics Lab
- **Author:** Faizan-15
- **Delivery Window:** November 30 – December 14, 2026 (14 Days)
- **Target Sign-Off Date:** December 1, 2026

## Selected Architecture
- **Status:** `Pending Final Lock-In (Dec 1, 2026)`
- **Candidates Under Review:**
  1. **Option A — AeroTwin 3D:** Quadcopter Drone Flight & LiDAR Obstacle Simulator
  2. **Option B — RoboSort 3D:** Industrial 4-DOF Robotic Arm & Automated Conveyor Workcell
  3. **Option C — SmartGrid 3D:** Sun-Tracking Solar & Wind Microgrid Digital Twin

## Core Compliance Checklist
- [ ] Built strictly with VPython primitives (`box`, `sphere`, `cylinder`, `pyramid`, `ring`)
- [ ] Dark-mode 3D scene with controlled lighting budget
- [ ] Smooth `rate(60)` simulation loop with decoupled `kinematics.py`
- [ ] Direct 3D object click interaction (`scene.bind('click', ...)`)
- [ ] 4 distinct camera view presets + 1-click Reset recovery
- [ ] Safety bounds / error-prevention override + dual-coded accessibility HUD (`wtext`)
