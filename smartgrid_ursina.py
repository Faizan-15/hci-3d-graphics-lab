import math
import random
from ursina import (
    AmbientLight,
    DirectionalLight,
    Entity,
    Sky,
    Text,
    Ursina,
    Vec3,
    camera,
    color,
    held_keys,
    time,
)
from ursina.shaders import lit_with_shadows_shader

app = Ursina(title="SmartGrid 3D — Open-World City Engineer (Ursina/Panda3D)", borderless=False)
Entity.default_shader = lit_with_shadows_shader

# Sky & Lighting (Dynamic Sun + Real-Time Shadows)
sky = Sky(color=color.rgb32(12, 18, 36), unlit=True)
sun_light = DirectionalLight(shadows=True, color=color.white)
sun_light.look_at(Vec3(1, -1, 1))
ambient = AmbientLight(color=color.rgba32(70, 95, 140, 120))

sun_sphere = Entity(model="sphere", scale=3.0, color=color.yellow, unlit=True)

# Ground & Roads
ground = Entity(model="cube", scale=(90, 0.5, 90), position=(0, -0.25, 0), color=color.rgb32(15, 23, 42), collider="box")
road_h = Entity(model="cube", scale=(86, 0.04, 5), position=(0, 0.02, 4), color=color.rgb32(30, 41, 59))
road_v = Entity(model="cube", scale=(5, 0.04, 86), position=(0, 0.02, 0), color=color.rgb32(30, 41, 59))

# Smart-City Buildings & Windows
windows = []
b_specs = [
    (12, 4, -10, 5, 8, 5),
    (20, 6, -8, 6, 12, 6),
    (14, 3.5, 12, 5, 7, 5),
    (22, 5, 14, 6, 10, 6),
    (-18, 4, 14, 5, 8, 5),
    (-20, 3, -16, 6, 6, 6),
]
for x, y, z, w, h, d in b_specs:
    Entity(model="cube", position=(x, y, z), scale=(w, h, d), color=color.rgb32(30, 41, 59), collider="box")
    for f in range(3):
        win = Entity(
            model="cube",
            position=(x, y - h * 0.25 + f * (h * 0.28), z + d / 2 + 0.05),
            scale=(w * 0.7, 0.5, 0.06),
            color=color.yellow,
            unlit=True,
        )
        windows.append(win)

# Solar Farm & Wind Turbines
solar_panels = []
for x in (-16, -11):
    Entity(model="cube", position=(x, 0.7, 10), scale=(0.25, 1.4, 0.25), color=color.gray)
    panel = Entity(model="cube", position=(x, 1.45, 10), scale=(3.2, 0.15, 2.2), color=color.rgb32(29, 78, 216))
    solar_panels.append(panel)

turbines = []
for x in (-16, -11):
    Entity(model="cube", position=(x, 3, -10), scale=(0.4, 6, 0.4), color=color.light_gray)
    hub = Entity(parent=None, model="sphere", position=(x, 6, -9.6), scale=0.65, color=color.white)
    rotor = Entity(position=(x, 6, -9.55))
    for i in range(3):
        pivot = Entity(parent=rotor, rotation_z=i * 120)
        Entity(
            parent=pivot,
            model="cube",
            scale=(2.4, 0.22, 0.06),
            position=(1.2, 0, 0),
            color=color.white,
        )
    turbines.append(rotor)

# Main Grid Substation + 3D Power Transmission Lines linking Solar & Wind -> Substation -> City
substation_pos = Vec3(0, 1.0, 4)
Entity(model="cube", position=substation_pos, scale=(3.4, 2.0, 2.8), color=color.rgb32(30, 58, 95))
substation_led = Entity(model="sphere", position=substation_pos + Vec3(0, 1.5, 0), scale=0.7, color=color.green, unlit=True)

def make_grid_line(p1, p2, col):
    mid = (p1 + p2) * 0.5
    line = Entity(model="cube", position=mid, scale=(0.22, 0.22, (p2 - p1).length()), color=col, unlit=True)
    line.look_at(p2)
    return line

grid_lines = {
    "solar": make_grid_line(Vec3(-13.5, 0.8, 10), substation_pos, color.cyan),
    "wind": make_grid_line(Vec3(-13.5, 0.8, -10), substation_pos, color.cyan),
    "city": make_grid_line(substation_pos, Vec3(12, 1.0, 4), color.green),
}

# Faultable Grid Stations
stations = {
    "solar": {"pos": Vec3(-13.5, 0.8, 10), "fault": False, "ok_color": color.cyan},
    "wind": {"pos": Vec3(-13.5, 0.8, -10), "fault": False, "ok_color": color.cyan},
    "city": {"pos": Vec3(6, 1.0, 4), "fault": False, "ok_color": color.green},
}
for st in stations.values():
    st["box"] = Entity(model="cube", position=st["pos"], scale=(2.2, 1.6, 2.2), color=color.rgb32(51, 65, 85))
    st["beacon"] = Entity(model="sphere", position=st["pos"] + Vec3(0, 1.5, 0), scale=0.8, color=st["ok_color"], unlit=True)

# 3D Engineer Character
player = Entity(position=(0, 0, 12))
torso = Entity(parent=player, model="cube", position=(0, 1.25, 0), scale=(0.7, 0.9, 0.4), color=color.azure)
head = Entity(parent=player, model="sphere", position=(0, 1.95, 0), scale=0.55, color=color.rgb32(253, 230, 138))
leg_l = Entity(parent=player, model="cube", position=(-0.18, 0.4, 0), scale=(0.25, 0.8, 0.25), color=color.dark_gray)
leg_r = Entity(parent=player, model="cube", position=(0.18, 0.4, 0), scale=(0.25, 0.8, 0.25), color=color.dark_gray)

# HUD
hud_text = Text(text="", position=(-0.86, 0.46), scale=1.05, color=color.white)
prompt_text = Text(text="PRESS [E] TO REPAIR FAULT (+200)", position=(-0.25, -0.35), scale=1.3, color=color.yellow, enabled=False)
help_text = Text(
    text="WASD: Move | Shift: Sprint | Space: Jump | E: Repair | 1-5: Views | Scroll/+/-: Zoom | [/]: Load | G: Start | T: Day/Night",
    position=(-0.88, -0.46),
    scale=0.76,
    color=color.light_gray,
)

state = {
    "game_active": False,
    "game_over": False,
    "score": 0.0,
    "repairs": 0,
    "stability": 100.0,
    "time_left": 60.0,
    "next_fault": 3.0,
    "time_of_day": 12.0,
    "wind_speed": 10.0,
    "city_load": 70.0,
    "battery_soc": 75.0,
    "auto_cycle": True,
    "cam_mode": "1",
    "cam_zoom": 1.0,
    "vy": 0.0,
    "on_ground": True,
    "walk_phase": 0.0,
}


def start_shift():
    state["game_active"] = True
    state["game_over"] = False
    state["score"] = 0.0
    state["repairs"] = 0
    state["stability"] = 100.0
    state["time_left"] = 60.0
    state["next_fault"] = 2.5
    player.position = Vec3(0, 0, 12)
    for st in stations.values():
        st["fault"] = False
        st["beacon"].color = st["ok_color"]


def input(key):
    if key == "g":
        start_shift()
    elif key == "t":
        state["auto_cycle"] = not state["auto_cycle"]
    elif key in ("1", "2", "3", "4", "5"):
        state["cam_mode"] = key
    elif key == "[":
        state["city_load"] = max(20.0, state["city_load"] - 10.0)
    elif key == "]":
        state["city_load"] = min(150.0, state["city_load"] + 10.0)
    elif key in ("scroll up", "=", "+"):
        state["cam_zoom"] = max(0.45, state["cam_zoom"] - 0.12)
    elif key in ("scroll down", "-"):
        state["cam_zoom"] = min(2.5, state["cam_zoom"] + 0.12)
    elif key == "space" and state["on_ground"]:
        state["vy"] = 8.0
        state["on_ground"] = False
    elif key == "e":
        for name, st in stations.items():
            if st["fault"] and (player.position - st["pos"]).length() < 4.0:
                st["fault"] = False
                st["beacon"].color = st["ok_color"]
                grid_lines[name].color = st["ok_color"]
                state["repairs"] += 1
                state["score"] += 200
        if not any(s["fault"] for s in stations.values()):
            substation_led.color = color.green


def update():
    dt = time.dt

    # Sun Orbit & Dynamic Lighting
    if state["auto_cycle"]:
        state["time_of_day"] = (state["time_of_day"] + dt * 0.6) % 24.0
    theta = ((state["time_of_day"] - 6.0) / 24.0) * math.pi * 2.0
    sun_x = 34.0 * math.cos(theta)
    sun_y = 34.0 * math.sin(theta)
    sun_sphere.position = Vec3(sun_x, sun_y, -10)
    sun_sphere.enabled = sun_y > -3.0
    sun_light.position = Vec3(sun_x, max(5.0, sun_y), -10)
    sun_light.look_at(Vec3(0, 0, 0))

    day_factor = max(0.0, min(1.0, sun_y / 34.0))
    sky.color = color.rgb32(int(10 + 45 * day_factor), int(16 + 80 * day_factor), int(32 + 125 * day_factor))
    is_day = sun_y > 0
    for w in windows:
        w.color = color.gray if is_day else color.yellow

    for panel in solar_panels:
        if is_day:
            tilt = math.degrees(math.atan2(sun_x - panel.x, max(0.5, sun_y - panel.y)))
            panel.rotation_z = max(-65.0, min(65.0, -tilt))
        else:
            panel.rotation_z = 0.0

    for r in turbines:
        r.rotation_z += 120 * dt

    # Character Movement
    move = Vec3(
        (held_keys["d"] or held_keys["right arrow"]) - (held_keys["a"] or held_keys["left arrow"]),
        0,
        (held_keys["w"] or held_keys["up arrow"]) - (held_keys["s"] or held_keys["down arrow"]),
    )
    spd = 14.0 if held_keys["shift"] else 8.5
    if move.length() > 0:
        move = move.normalized()
        player.position += move * spd * dt
        player.x = max(-36, min(36, player.x))
        player.z = max(-36, min(36, player.z))
        player.rotation_y = math.degrees(math.atan2(move.x, move.z))
        state["walk_phase"] += dt * spd * 1.4
        leg_l.rotation_x = math.sin(state["walk_phase"]) * 35
        leg_r.rotation_x = -math.sin(state["walk_phase"]) * 35
    else:
        leg_l.rotation_x = 0
        leg_r.rotation_x = 0

    # Jump & Gravity
    state["vy"] -= 20.0 * dt
    player.y += state["vy"] * dt
    if player.y <= 0:
        player.y = 0
        state["vy"] = 0
        state["on_ground"] = True

    # Proximity Repair Prompt
    near_fault = any(st["fault"] and (player.position - st["pos"]).length() < 4.0 for st in stations.values())
    prompt_text.enabled = near_fault

    # Gameplay Loop
    if state["game_active"] and not state["game_over"]:
        state["time_left"] = max(0.0, state["time_left"] - dt)
        state["next_fault"] -= dt
        if state["next_fault"] <= 0:
            name = random.choice(list(stations.keys()))
            pick = stations[name]
            pick["fault"] = True
            pick["beacon"].color = color.red
            grid_lines[name].color = color.red
            substation_led.color = color.red
            state["next_fault"] = random.uniform(4.0, 7.5)

        f_count = sum(1 for st in stations.values() if st["fault"])
        if f_count > 0:
            state["stability"] = max(0.0, state["stability"] - 4.5 * f_count * dt)
        else:
            state["stability"] = min(100.0, state["stability"] + 1.5 * dt)
            state["score"] += 10.0 * dt

        if state["stability"] <= 0 or state["time_left"] <= 0:
            state["game_active"] = False
            state["game_over"] = True

    # Electricity Supply, Load & Battery Management
    solar_kw = 0.0 if (stations["solar"]["fault"] or not is_day) else 95.0 * day_factor
    wind_kw = 0.0 if stations["wind"]["fault"] else min(85.0, (state["wind_speed"] ** 1.4) * 0.95)
    total_supply = solar_kw + wind_kw
    net_kw = total_supply - state["city_load"]
    state["battery_soc"] = max(0.0, min(100.0, state["battery_soc"] + (net_kw / 120.0) * dt * 15.0))

    # Multiple HCI Camera Views (1: Follow, 2: Front, 3: Side, 4: Top Grid, 5: Isometric)
    z = state["cam_zoom"]
    if state["cam_mode"] == "1":
        camera.position = player.position + Vec3(0, 6.5, -11.5) * z
        camera.look_at(player.position + Vec3(0, 1.5, 0))
    elif state["cam_mode"] == "2":
        camera.position = Vec3(0, 8, -34) * z
        camera.look_at(Vec3(0, 2, 0))
    elif state["cam_mode"] == "3":
        camera.position = Vec3(-36, 9, 0) * z
        camera.look_at(Vec3(0, 2, 0))
    elif state["cam_mode"] == "4":
        camera.position = Vec3(0, 48 * z, 0.1)
        camera.look_at(Vec3(0, 0, 0))
    elif state["cam_mode"] == "5":
        camera.position = Vec3(26, 22, -26) * z
        camera.look_at(Vec3(0, 2, 0))

    view_names = {"1": "Follow", "2": "Front", "3": "Side", "4": "Top Grid", "5": "Isometric"}
    status = "GAME OVER" if state["game_over"] else ("ACTIVE" if state["game_active"] else "PRESS [G] TO START")
    hud_text.text = (
        f"SMARTGRID 3D | {status} | View[{state['cam_mode']}]: {view_names[state['cam_mode']]} | "
        f"Score: {int(state['score'])} | Stab: {state['stability']:.0f}% | Time: {state['time_left']:.1f}s\n"
        f"Solar: {solar_kw:.0f}kW + Wind: {wind_kw:.0f}kW = {total_supply:.0f}kW | "
        f"City Load: {state['city_load']:.0f}kW | Battery: {state['battery_soc']:.0f}% | Sun: {state['time_of_day']:04.1f}h"
    )


app.run()
