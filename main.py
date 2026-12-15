import random
from vpython import color, mag, norm, rate, vector

from entities import build_entities
from environment import build_environment, create_scene
from hci_ui import build_ui
from kinematics import (
    animate_orbs_and_hazards,
    compute_energy_balance,
    sync_drone_rig,
    update_energy_meters,
    update_power_pulses,
    update_solar_panels,
    update_sun_and_lighting,
    update_wind_turbines,
)
from telemetry import create_telemetry_hud, update_telemetry_hud


def main():
    scene = create_scene()
    env = build_environment()
    entities = build_entities()

    state = {
        "time_of_day": 12.0,
        "wind_speed": 10.0,
        "city_load": 70.0,
        "battery_soc": 75.0,
        "auto_cycle": False,
        "game_active": False,
        "game_over": False,
        "score": 0.0,
        "coins_collected": 0,
        "combo": 0,
        "drone_hp": 100.0,
        "drone_energy": 100.0,
        "stability": 100.0,
        "time_left": 60.0,
        "next_event_in": 3.5,
        "active_camera": "City Overview",
        "drone_pos": vector(0, 3.2, 8),
        "drone_vel": vector(0, 0, 0),
        "keys": set(),
        "faults": {"solar": False, "wind": False, "city": False},
    }

    sliders = build_ui(scene, env, state, entities)
    hud = create_telemetry_hud(scene)

    dt = 1.0 / 60.0
    pulse_phase = 0.0
    elapsed = 0.0
    heading = vector(0, 0, -1)

    while True:
        rate(60)
        elapsed += dt

        if state["auto_cycle"]:
            state["time_of_day"] = (state["time_of_day"] + 0.03) % 24.0
            sliders["time"].value = state["time_of_day"]

        sun_pos, _, is_day = update_sun_and_lighting(entities, env, state["time_of_day"], scene=scene)
        update_solar_panels(entities, sun_pos, is_day)
        update_wind_turbines(entities, state["wind_speed"], dt=dt)

        pulse_phase = (pulse_phase + 0.015) % 1.0
        update_power_pulses(entities, env, state["faults"], pulse_phase)
        animate_orbs_and_hazards(entities, elapsed)

        # 3D Maintenance Drone Flight Physics (WASD/Arrows + Q/E + Shift Turbo)
        keys = state["keys"]
        move = vector(0, 0, 0)
        if "w" in keys or "up" in keys:
            move.z -= 1
        if "s" in keys or "down" in keys:
            move.z += 1
        if "a" in keys or "left" in keys:
            move.x -= 1
        if "d" in keys or "right" in keys:
            move.x += 1
        if "q" in keys:
            move.y += 1
        if "e" in keys:
            move.y -= 1

        speed = 13.0
        if "shift" in keys and state["drone_energy"] > 0:
            speed = 22.0
            state["drone_energy"] = max(0.0, state["drone_energy"] - 25.0 * dt)
        else:
            state["drone_energy"] = min(100.0, state["drone_energy"] + 8.0 * dt)

        if mag(move) > 0:
            dir_vec = norm(move)
            heading = vector(dir_vec.x, 0, dir_vec.z) if (dir_vec.x != 0 or dir_vec.z != 0) else heading
            state["drone_pos"] += dir_vec * speed * dt
            state["drone_pos"].x = max(-19.0, min(19.0, state["drone_pos"].x))
            state["drone_pos"].y = max(1.2, min(11.0, state["drone_pos"].y))
            state["drone_pos"].z = max(-13.0, min(13.0, state["drone_pos"].z))

        sync_drone_rig(entities["drone_rig"], state["drone_pos"], heading=heading)

        # Dynamic Camera Modes
        if state["active_camera"] == "Drone Chase Cam":
            scene.camera.pos = state["drone_pos"] - heading * 7.5 + vector(0, 3.5, 0)
            scene.camera.axis = heading * 7.5 + vector(0, -2.5, 0)
        elif state["active_camera"] == "Cockpit Cam":
            scene.camera.pos = state["drone_pos"] + heading * 0.7
            scene.camera.axis = heading * 10.0 + vector(0, -1.0, 0)

        # Substation Docking Pad Fast-Charge
        if mag(state["drone_pos"] - vector(0, 2.0, 4)) < 2.8:
            state["drone_energy"] = min(100.0, state["drone_energy"] + 35.0 * dt)
            state["drone_hp"] = min(100.0, state["drone_hp"] + 15.0 * dt)

        # Spacebar Proximity Repair
        if " " in keys:
            line_centers = {
                "solar": (env["lines"]["solar"].pos + env["lines"]["solar"].axis * 0.5, color.cyan),
                "wind": (env["lines"]["wind"].pos + env["lines"]["wind"].axis * 0.5, color.cyan),
                "city": (env["lines"]["city"].pos + env["lines"]["city"].axis * 0.5, color.green),
            }
            for key, (center_pos, ok_col) in line_centers.items():
                if state["faults"][key] and mag(state["drone_pos"] - center_pos) < 5.5:
                    state["faults"][key] = False
                    env["lines"][key].color = ok_col
                    if state["game_active"]:
                        state["score"] += 150
            if not any(state["faults"].values()):
                env["substation_led"].color = color.green

        # Collectible Orbs & Lightning Hazard Collisions
        for orb in entities["orbs"]:
            if orb["active"] and mag(state["drone_pos"] - orb["core"].pos) < 1.3:
                orb["active"] = False
                orb["core"].visible = False
                orb["halo"].visible = False
                state["coins_collected"] += 1
                state["score"] += 250
                state["drone_energy"] = min(100.0, state["drone_energy"] + 20.0)

        for hz in entities["hazards"]:
            if mag(state["drone_pos"] - hz["core"].pos) < 1.35:
                state["drone_hp"] = max(0.0, state["drone_hp"] - 28.0 * dt)

        balance = compute_energy_balance(
            sun_pos_y=sun_pos.y,
            is_day=is_day,
            wind_speed=state["wind_speed"],
            city_load=state["city_load"],
            battery_soc=state["battery_soc"],
            fault_state=state["faults"],
            dt=dt,
        )
        state["battery_soc"] = balance["battery_soc"]
        update_energy_meters(entities, balance)

        # 60-second Arcade Gameplay Loop
        if state["game_active"] and not state["game_over"]:
            state["time_left"] = max(0.0, state["time_left"] - dt)
            state["next_event_in"] -= dt
            if state["next_event_in"] <= 0:
                target = random.choice(["solar", "wind", "city"])
                state["faults"][target] = True
                env["lines"][target].color = color.red
                env["substation_led"].color = color.red
                state["next_event_in"] = random.uniform(4.0, 7.5)

            fault_count = sum(state["faults"].values())
            if fault_count > 0 or balance["net_kw"] < -25.0:
                state["stability"] = max(0.0, state["stability"] - (4.5 * max(1, fault_count)) * dt)
            else:
                state["stability"] = min(100.0, state["stability"] + 1.5 * dt)
                state["score"] += 10.0 * dt

            if state["stability"] <= 0.0 or state["drone_hp"] <= 0.0 or state["time_left"] <= 0.0:
                state["game_active"] = False
                state["game_over"] = True

        update_telemetry_hud(hud, state, balance, is_day)


if __name__ == "__main__":
    main()
