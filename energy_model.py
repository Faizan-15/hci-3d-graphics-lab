"""Pure-Python microgrid energy calculations.

Keeping the numerical model independent from VPython makes it easy to test,
reuse in a CLI, or connect to future telemetry/forecasting components.
"""
import math


def compute_energy_balance(
    sun_pos_y,
    is_day,
    wind_speed,
    city_load,
    battery_soc,
    fault_state,
    dt=1.0 / 60.0,
):
    """Return generation, load, net power and the updated battery state.

    Inputs from UI controls are clamped to physically meaningful ranges so
    unexpected negative slider/API values cannot produce complex power values
    or an invalid state of charge.
    """
    values = (sun_pos_y, wind_speed, city_load, battery_soc, dt)
    if not all(math.isfinite(float(value)) for value in values):
        raise ValueError("Energy model inputs must all be finite numbers.")

    wind_speed = max(0.0, float(wind_speed))
    city_load = max(0.0, float(city_load))
    battery_soc = min(100.0, max(0.0, float(battery_soc)))
    dt = max(0.0, float(dt))

    if fault_state.get("solar", False) or not is_day:
        solar_kw = 0.0
    else:
        solar_factor = max(0.0, min(1.0, float(sun_pos_y) / 22.0))
        solar_kw = 95.0 * solar_factor

    if fault_state.get("wind", False):
        wind_kw = 0.0
    else:
        wind_kw = min(85.0, wind_speed ** 1.4 * 0.95)

    total_supply = solar_kw + wind_kw
    net_kw = total_supply - city_load
    soc_delta = (net_kw / 120.0) * dt * 15.0
    new_soc = max(0.0, min(100.0, battery_soc + soc_delta))

    return {
        "solar_kw": solar_kw,
        "wind_kw": wind_kw,
        "total_supply": total_supply,
        "city_load": city_load,
        "net_kw": net_kw,
        "battery_soc": new_soc,
    }
