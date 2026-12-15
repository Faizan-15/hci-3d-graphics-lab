import math
from vpython import color, norm, vector


def compute_sun_position(time_of_day, orbit_radius=22.0):
    """Return parametric 3D Sun position (x, y, z) and elevation angle in degrees."""
    theta = ((time_of_day - 6.0) / 24.0) * 2.0 * math.pi
    x = orbit_radius * math.cos(theta)
    y = orbit_radius * math.sin(theta)
    elevation_deg = math.degrees(theta)
    return vector(x, y, -2.0), elevation_deg


def update_sun_and_lighting(entities, env, time_of_day, scene=None):
    """Update Sun position, directional light, sky tone, and city window illumination."""
    sun_pos, elev_deg = compute_sun_position(time_of_day)
    sun = entities["sun"]
    sun.pos = sun_pos
    sun.visible = sun_pos.y > -2.0

    is_day = sun_pos.y > 0.0
    entities["sun_light"].direction = norm(sun_pos) if is_day else vector(0, 1, 0)
    entities["sun_light"].color = color.white if is_day else vector(0.12, 0.14, 0.22)

    if scene is not None:
        day_factor = max(0.0, min(1.0, sun_pos.y / 22.0))
        scene.background = vector(
            0.03 + 0.05 * day_factor,
            0.05 + 0.11 * day_factor,
            0.10 + 0.18 * day_factor,
        )

    for win in env["windows"]:
        win.color = vector(0.25, 0.25, 0.3) if is_day else color.yellow
        win.emissive = not is_day

    return sun_pos, elev_deg, is_day


def update_solar_panels(entities, sun_pos, is_day):
    """Align solar panel normals toward the Sun when above the horizon."""
    for item in entities["solar_panels"]:
        panel = item["panel"]
        if is_day:
            to_sun = norm(sun_pos - panel.pos)
            panel.up = to_sun
        else:
            panel.up = vector(0, 1, 0)


def update_wind_turbines(entities, wind_speed, dt=1.0 / 60.0):
    """Rotate 3-blade wind turbine rotors around Z-axis proportional to wind speed."""
    angular_step = wind_speed * 0.35 * dt
    if angular_step <= 0:
        return
    z_axis = vector(0, 0, 1)
    for turbine in entities["turbines"]:
        hub_pos = turbine["hub"].pos
        for blade in turbine["blades"]:
            blade.rotate(angle=angular_step, axis=z_axis, origin=hub_pos)


def compute_energy_balance(sun_pos_y, is_day, wind_speed, city_load, battery_soc, fault_state, dt=1.0 / 60.0):
    """Compute Solar kW, Wind kW, Total Supply, and updated Battery SoC %."""
    if fault_state["solar"] or not is_day:
        solar_kw = 0.0
    else:
        solar_factor = max(0.0, min(1.0, sun_pos_y / 22.0))
        solar_kw = 95.0 * solar_factor

    if fault_state["wind"]:
        wind_kw = 0.0
    else:
        wind_kw = min(85.0, (wind_speed ** 1.4) * 0.95)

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


def update_energy_meters(entities, balance):
    """Scale 3D energy meter cylinders along Y-axis."""
    meters = entities["meters"]
    meters["solar"].axis = vector(0, max(0.2, (balance["solar_kw"] / 100.0) * 6.0), 0)
    meters["wind"].axis = vector(0, max(0.2, (balance["wind_kw"] / 100.0) * 6.0), 0)
    meters["load"].axis = vector(0, max(0.2, (balance["city_load"] / 150.0) * 6.0), 0)
    meters["battery"].axis = vector(0, max(0.2, (balance["battery_soc"] / 100.0) * 6.0), 0)


def update_power_pulses(entities, env, fault_state, pulse_phase):
    """Move glowing power packets along active transmission lines."""
    lines = env["lines"]
    pulses = entities["pulses"]
    for key in ("solar", "wind", "city"):
        p = pulses[key]
        if fault_state[key]:
            p.visible = False
        else:
            p.visible = True
            line = lines[key]
            p.pos = line.pos + line.axis * pulse_phase


def sync_drone_rig(rig, new_pos, heading=vector(0, 0, -1)):
    """Keep all parts of the player drone rig aligned to drone position."""
    rig["hub"].pos = new_pos
    rig["ring"].pos = new_pos
    rig["ring"].rotate(angle=0.08, axis=vector(0, 1, 0), origin=new_pos)
    rig["headlight"].pos = new_pos + heading * 0.6
    rig["arm1"].pos = new_pos - vector(0.8, 0, 0)
    rig["arm2"].pos = new_pos - vector(0, 0, 0.8)


def animate_orbs_and_hazards(entities, time_elapsed):
    """Floating bobbing and rotation animation for collectibles and hazard storms."""
    # Orbs: bob up/down and spin halo
    for i, orb in enumerate(entities["orbs"]):
        if not orb["active"]:
            continue
        bob = math.sin(time_elapsed * 3.0 + i) * 0.25
        cur_pos = orb["base_pos"] + vector(0, bob, 0)
        orb["core"].pos = cur_pos
        orb["halo"].pos = cur_pos
        orb["halo"].rotate(angle=0.06, axis=vector(0, 1, 0), origin=cur_pos)

    # Hazards: spin and oscillate in 3D
    for i, hz in enumerate(entities["hazards"]):
        h_bob = math.cos(time_elapsed * 2.2 + i * 1.5) * 0.35
        drift = math.sin(time_elapsed * 1.8 + i) * 0.8
        cur_pos = hz["base_pos"] + vector(drift, h_bob, 0)
        hz["core"].pos = cur_pos
        hz["spike"].pos = cur_pos - vector(0, 1.1, 0)
        hz["spike"].rotate(angle=0.09, axis=vector(0, 1, 0), origin=cur_pos)
