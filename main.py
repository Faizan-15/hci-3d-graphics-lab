from vpython import rate

from entities import build_entities
from environment import build_environment, create_scene
from hci_ui import build_ui
from kinematics import (
    compute_energy_balance,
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
        "faults": {"solar": False, "wind": False, "city": False},
    }

    sliders = build_ui(scene, env, state)
    hud = create_telemetry_hud(scene)

    dt = 1.0 / 60.0
    pulse_phase = 0.0
    while True:
        rate(60)
        if state["auto_cycle"]:
            state["time_of_day"] = (state["time_of_day"] + 0.03) % 24.0
            sliders["time"].value = state["time_of_day"]
        sun_pos, _, is_day = update_sun_and_lighting(entities, env, state["time_of_day"], scene=scene)
        update_solar_panels(entities, sun_pos, is_day)
        update_wind_turbines(entities, state["wind_speed"], dt=dt)

        pulse_phase = (pulse_phase + 0.015) % 1.0
        update_power_pulses(entities, env, state["faults"], pulse_phase)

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
        update_telemetry_hud(hud, state, balance, is_day)


if __name__ == "__main__":
    main()
