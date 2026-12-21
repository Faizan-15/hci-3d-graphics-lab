import math
import random
from ursina import (
    AmbientLight,
    Button,
    DirectionalLight,
    Entity,
    PointLight,
    Sky,
    Text,
    Ursina,
    Vec3,
    application,
    camera,
    color,
    held_keys,
    lerp,
    time,
    window,
)
from ursina.shaders import lit_with_shadows_shader

app = Ursina(
    title="SmartGrid 3D — Open-World City Engineer (Ursina/Panda3D)",
    borderless=False,
    size=(1280, 720),
)
Entity.default_shader = lit_with_shadows_shader

# Configure Ursina window & background
window.color = color.rgb32(10, 15, 30)
# Keep the FPS indicator inside the client area on lower-resolution displays.
window.fps_counter.enabled = False
window.center_on_screen()

# Sky and Lighting (dynamic daylight with warm nighttime city lighting)
sky = Sky(color=color.rgb32(82, 145, 198), unlit=True)
sun_light = DirectionalLight(shadows=True, color=color.rgb32(255, 244, 220))
sun_light.look_at(Vec3(1, -1, 1))
# A separate warm directional source approximates the combined streetlight spill
# and provides real shadow maps after the Sun has gone below the town plane.
night_shadow_light = DirectionalLight(shadows=True, color=color.rgb32(255, 177, 102), enabled=False)
night_shadow_light.position = Vec3(18, 12, -14)
night_shadow_light.look_at(Vec3(0, 0, 0))
ambient = AmbientLight(color=color.rgba32(98, 110, 125, 255))
sun_sphere = Entity(model="sphere", scale=3.5, color=color.rgb32(255, 230, 145), unlit=True)

# Ground, boulevard, sidewalks, lane paint, and crosswalks
ground = Entity(model="cube", scale=(90, 0.5, 90), position=(0, -0.25, 0), color=color.rgb32(70, 91, 68), collider="box")
road_h = Entity(model="cube", scale=(86, 0.06, 7.2), position=(0, 0.02, 4), color=color.rgb32(43, 48, 54))
road_v = Entity(model="cube", scale=(7.2, 0.06, 86), position=(0, 0.02, 0), color=color.rgb32(43, 48, 54))
sidewalk_color = color.rgb32(153, 155, 148)
for z in (-0.1, 8.1):
    Entity(model="cube", scale=(86, 0.18, 1.1), position=(0, 0.12, z), color=sidewalk_color)
for x in (-4.1, 4.1):
    Entity(model="cube", scale=(1.1, 0.18, 86), position=(x, 0.12, 0), color=sidewalk_color)
for z in (-0.72, 8.72):
    Entity(model="cube", scale=(86, 0.22, 0.22), position=(0, 0.10, z), color=color.rgb32(186, 185, 171))
for x in (-4.72, 4.72):
    Entity(model="cube", scale=(0.22, 0.22, 86), position=(x, 0.10, 0), color=color.rgb32(186, 185, 171))
for x in range(-39, 40, 7):
    Entity(model="cube", position=(x, 0.075, 4), scale=(3.0, 0.035, 0.16), color=color.rgb32(225, 217, 185), unlit=True)
for z in range(-39, 40, 7):
    Entity(model="cube", position=(0, 0.075, z), scale=(0.16, 0.035, 3.0), color=color.rgb32(225, 217, 185), unlit=True)
for cross_x in (-10, 10):
    for stripe in range(-3, 4):
        Entity(model="cube", position=(cross_x + stripe * 0.58, 0.08, 4), scale=(0.30, 0.04, 5.8), color=color.rgb32(232, 230, 218), unlit=True)
for cross_z in (-14, 14):
    for stripe in range(-3, 4):
        Entity(model="cube", position=(0, 0.08, cross_z + stripe * 0.58), scale=(5.8, 0.04, 0.30), color=color.rgb32(232, 230, 218), unlit=True)

# City blocks: varied tower heights, rooflines, storefronts, and window grids.
windows = []
facade_palette = [color.rgb32(91, 106, 117), color.rgb32(113, 116, 113), color.rgb32(78, 94, 108),
                  color.rgb32(130, 123, 105), color.rgb32(92, 100, 95)]
b_specs = [
    (12, -10, 5, 8, 5), (20, -8, 6, 12, 6), (14, 12, 5, 7, 5), (22, 14, 6, 10, 6),
    (-18, 14, 5, 8, 5), (-20, -16, 6, 6, 6), (-34, -29, 7, 13, 7), (-24, -34, 6, 9, 6),
    (-35, 29, 7, 14, 7), (33, -32, 7, 16, 7), (34, -16, 6, 10, 7), (34, 1, 8, 13, 7),
    (33, 30, 7, 9, 8),
]

def build_building(x, z, width, height, depth, index):
    facade = facade_palette[index % len(facade_palette)]
    Entity(model="cube", position=(x, height * 0.5, z), scale=(width, height, depth), color=facade, collider="box")
    Entity(model="cube", position=(x, 0.28, z), scale=(width + 0.38, 0.56, depth + 0.38), color=color.rgb32(69, 76, 78))
    Entity(model="cube", position=(x, height + 0.12, z), scale=(width + 0.35, 0.24, depth + 0.35), color=color.rgb32(166, 164, 151))
    rows = max(2, min(5, int(height / 2.3)))
    columns = max(2, min(3, int(width / 2.0)))
    win_w = min(0.95, width / (columns + 1) * 0.62)
    win_h = min(0.78, (height - 1.0) / (rows + 0.5) * 0.60)
    for row in range(rows):
        wy = 1.0 + row * ((height - 1.8) / max(1, rows - 1))
        for col in range(columns):
            wx = x - width * 0.5 + (col + 1) * width / (columns + 1)
            for face in (-1, 1):
                glass = Entity(model="cube", position=(wx, wy, z + face * (depth * 0.5 + 0.035)),
                               scale=(win_w, win_h, 0.055), color=color.rgb32(87, 139, 158), unlit=True)
                windows.append(glass)
            sx = x + width * 0.5 + 0.035
            sz = z - depth * 0.22 + col * depth * 0.44
            glass = Entity(model="cube", position=(sx, wy, sz), scale=(0.055, win_h, win_w),
                           color=color.rgb32(87, 139, 158), unlit=True)
            windows.append(glass)
    for dx in (-width * 0.22, width * 0.22):
        Entity(model="cube", position=(x + dx, height + 0.48, z), scale=(0.72, 0.48, 0.85), color=color.rgb32(77, 83, 82))
    Entity(model="cube", position=(x, 1.0, z - depth * 0.5 - 0.05), scale=(width * 0.72, 0.48, 0.10), color=color.rgb32(43, 62, 72), unlit=True)
    Entity(model="cube", position=(x, 1.72, z - depth * 0.5 - 0.08), scale=(width * 0.62, 0.16, 0.12),
           color=color.rgb32(211, 143, 76), unlit=True)

for building_index, spec in enumerate(b_specs):
    build_building(*spec, building_index)

# Small trees and street lamps establish scale and add detail along the avenues.
trees = []
for tx, tz in [(-29, -17), (-29, 1), (-29, 19), (-29, 37), (28, -24), (27, -5), (28, 19), (25, 38),
               (-8, -25), (9, -25), (-8, 25), (9, 25)]:
    Entity(model="cube", position=(tx, 1.05, tz), scale=(0.38, 2.1, 0.38), color=color.rgb32(102, 74, 50))
    canopy = Entity(model="sphere", position=(tx, 2.45, tz), scale=(2.5, 2.7, 2.5), color=color.rgb32(49, 105, 69))
    Entity(model="sphere", position=(tx - 0.55, 2.25, tz + 0.35), scale=(1.4, 1.55, 1.4), color=color.rgb32(62, 124, 77))
    trees.append(canopy)

street_lamps = []
street_light_sources = []
def make_street_lamp(x, z, arm_x=0.7):
    Entity(model="cube", position=(x, 2.9, z), scale=(0.17, 5.8, 0.17), color=color.rgb32(65, 70, 74))
    Entity(model="cube", position=(x + arm_x * 0.45, 5.65, z), scale=(0.95, 0.14, 0.14), color=color.rgb32(65, 70, 74))
    bulb = Entity(model="sphere", position=(x + arm_x, 5.52, z), scale=0.32, color=color.rgb32(168, 177, 180), unlit=True)
    # PointLight supplies local warm spill around each lamp; the dedicated
    # night shadow light above supplies stable shadow maps for the whole town.
    street_light = PointLight(position=(x + arm_x, 5.35, z), color=color.rgb32(255, 193, 115))
    street_lamps.append(bulb)
    street_light_sources.append(street_light)
for lx in (-36, -24, -12, 12, 24, 36):
    make_street_lamp(lx, -0.05, 1)
    make_street_lamp(lx, 8.05, -1)
for lz in (-35, -25, -15, 25, 35):
    make_street_lamp(-4.05, lz, 1)
    make_street_lamp(4.05, lz, -1)

# Parked compact cars along the boulevard, built from simple low-poly parts.
def make_car(x, z, heading, paint):
    car = Entity(position=(x, 0, z), rotation_y=heading)
    Entity(parent=car, model="cube", position=(0, 0.67, 0), scale=(1.85, 0.62, 3.45), color=paint)
    Entity(parent=car, model="cube", position=(0, 1.16, -0.05), scale=(1.50, 0.58, 1.75), color=color.rgb32(45, 61, 71))
    Entity(parent=car, model="cube", position=(0, 1.17, 0.87), scale=(1.30, 0.40, 0.05), color=color.rgb32(100, 152, 168), unlit=True)
    Entity(parent=car, model="cube", position=(0, 1.17, -0.96), scale=(1.30, 0.40, 0.05), color=color.rgb32(100, 152, 168), unlit=True)
    for wx in (-0.96, 0.96):
        for wz in (-1.05, 1.05):
            Entity(parent=car, model="sphere", position=(wx, 0.38, wz), scale=(0.48, 0.52, 0.30), color=color.rgb32(30, 33, 36))
    for hx in (-0.62, 0.62):
        Entity(parent=car, model="cube", position=(hx, 0.72, 1.74), scale=(0.30, 0.18, 0.06), color=color.rgb32(255, 227, 163), unlit=True)
        Entity(parent=car, model="cube", position=(hx, 0.72, -1.74), scale=(0.30, 0.18, 0.06), color=color.rgb32(190, 49, 43), unlit=True)
    return car


make_car(23, 1.0, 90, color.rgb32(183, 58, 49))
make_car(-25, 7.0, -90, color.rgb32(49, 95, 147))
make_car(-2.9, -28, 0, color.rgb32(190, 164, 112))
make_car(2.9, 29, 180, color.rgb32(72, 119, 83))
service_vehicle = make_car(0, 12, 180, color.rgb32(44, 120, 196))
city_traffic = []
for x, z, heading, speed, paint in (
    (-36, 2.3, 90, 5.5, color.rgb32(183, 58, 49)),
    (6, 2.3, 90, 6.2, color.rgb32(196, 163, 89)),
    (35, 5.7, -90, 5.8, color.rgb32(72, 119, 83)),
    (-9, 5.7, -90, 6.6, color.rgb32(110, 117, 128)),
):
    traffic_car = make_car(x, z, heading, paint)
    city_traffic.append({"car": traffic_car, "direction": 1 if heading == 90 else -1, "speed": speed})

# Solar learning lab: both physical panels form one synchronized tracking array.
solar_array_center = Vec3(-13.5, 1.45, 10)
solar_control_pos = Vec3(-13.5, 0, 10)
solar_panels = []
for x in (-16.0, -11.0):
    Entity(model="cube", position=(x, 0.7, 10), scale=(0.28, 1.4, 0.28), color=color.rgb32(106, 112, 118))
    pivot = Entity(position=(x, 1.45, 10))
    Entity(parent=pivot, model="cube", position=(0, 0, 0), scale=(3.38, 2.38, 0.18), color=color.rgb32(41, 48, 57))
    Entity(parent=pivot, model="cube", position=(0, 0, 0.105), scale=(3.16, 2.16, 0.055), color=color.rgb32(26, 86, 155))
    for grid_x in (-0.52, 0.52):
        Entity(parent=pivot, model="cube", position=(grid_x, 0, 0.14), scale=(0.045, 2.08, 0.025), color=color.rgb32(137, 190, 211), unlit=True)
    Entity(parent=pivot, model="cube", position=(0, 0, 0.14), scale=(3.08, 0.045, 0.025), color=color.rgb32(137, 190, 211), unlit=True)
    pivot.rotation = Vec3(-55, 180, 0)
    solar_panels.append(pivot)

solar_panel_capacity_kw = 4.0  # total tracking-array capacity; the fixed-angle case is a reference
city_solar_capacity_kw = 95.0
solar_fault = {"kind": None, "timer": 0.0}
solar_metrics = {"fixed_eff": 0.0, "tracker_eff": 0.0, "tracker_error": 0.0,
                 "fixed_kw": 0.0, "tracker_kw": 0.0, "home_solar_kw": 0.0, "home_grid_kw": 0.0}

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

# Main Grid Substation & 3D Lines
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

stations = {
    "solar": {"pos": Vec3(-13.5, 0.8, 10), "fault": False, "ok_color": color.cyan},
    "wind": {"pos": Vec3(-13.5, 0.8, -10), "fault": False, "ok_color": color.cyan},
    "city": {"pos": Vec3(6, 1.0, 4), "fault": False, "ok_color": color.green},
}
for st in stations.values():
    st["box"] = Entity(model="cube", position=st["pos"], scale=(2.2, 1.6, 2.2), color=color.rgb32(51, 65, 85))
    st["beacon"] = Entity(model="sphere", position=st["pos"] + Vec3(0, 1.5, 0), scale=0.8, color=st["ok_color"], unlit=True)

# Third-person city engineer with workwear, safety vest, hard hat, arms, and boots.
player = Entity(position=(0, 0, 12))
torso = Entity(parent=player, model="cube", position=(0, 1.25, 0), scale=(0.72, 0.94, 0.42), color=color.rgb32(36, 57, 79))
vest = Entity(parent=player, model="cube", position=(0, 1.30, 0.225), scale=(0.50, 0.70, 0.045), color=color.rgb32(225, 156, 39), unlit=True)
head = Entity(parent=player, model="sphere", position=(0, 2.02, 0), scale=(0.48, 0.55, 0.46), color=color.rgb32(210, 164, 122))
hard_hat = Entity(parent=player, model="sphere", position=(0, 2.31, 0), scale=(0.56, 0.24, 0.52), color=color.rgb32(245, 189, 47))
leg_l = Entity(parent=player, model="cube", position=(-0.19, 0.42, 0), scale=(0.27, 0.78, 0.28), color=color.rgb32(36, 45, 55))
leg_r = Entity(parent=player, model="cube", position=(0.19, 0.42, 0), scale=(0.27, 0.78, 0.28), color=color.rgb32(36, 45, 55))
boot_l = Entity(parent=player, model="cube", position=(-0.19, 0.10, 0.10), scale=(0.32, 0.18, 0.48), color=color.rgb32(30, 33, 35))
boot_r = Entity(parent=player, model="cube", position=(0.19, 0.10, 0.10), scale=(0.32, 0.18, 0.48), color=color.rgb32(30, 33, 35))
arm_l = Entity(parent=player, model="cube", position=(-0.49, 1.23, 0), scale=(0.24, 0.78, 0.26), color=color.rgb32(36, 57, 79))
arm_r = Entity(parent=player, model="cube", position=(0.49, 1.23, 0), scale=(0.24, 0.78, 0.26), color=color.rgb32(36, 57, 79))

# Compact HUD panels keep telemetry readable without hiding the city view.
hud_background = Entity(parent=camera.ui, model="quad", position=(-0.55, 0.76, 0.1), scale=(0.86, 0.44), color=color.rgba32(5, 12, 24, 205), enabled=False)
hud_text = Text(text="", position=(-0.96, 0.94, -0.05), scale=0.62, color=color.white, enabled=False)
prompt_text = Text(text="PRESS [E] TO REPAIR FAULT (+200)", position=(-0.25, -0.30), scale=1.05, color=color.yellow, enabled=False)
vehicle_prompt_text = Text(text="", position=(-0.40, -0.22), scale=0.78, color=color.yellow, enabled=False)
help_background = Entity(parent=camera.ui, model="quad", position=(-0.50, -0.80, 0.1), scale=(0.96, 0.30), color=color.rgba32(5, 12, 24, 205), enabled=False)
WALK_HELP_TEXT = (
    "WALK WASD/arrows | Sprint Shift | Jump Space | E interact/enter car\n"
    "ARRAY M mode | Z/X azimuth | C/V tilt | G solar fault\n"
    "GRID F fault | Views 1-4 | Zoom wheel | Home 7/8 | Load [/] | Wind U/J\n"
    "SUN O/L time | Day cycle T | Pause P"
)
DRIVE_HELP_TEXT = (
    "DRIVE W/S throttle/brake | A/D steer | Space handbrake | E exit\n"
    "ARRAY M mode | Z/X azimuth | C/V tilt | G solar fault\n"
    "GRID F fault | Views 1-4 | Zoom wheel | Home 7/8 | Load [/] | Wind U/J\n"
    "SUN O/L time | Day cycle T | Pause P"
)
help_text = Text(
    text=WALK_HELP_TEXT,
    position=(-0.96, -0.69, -0.05),
    scale=0.43,
    color=color.white,
    enabled=False,
)
solar_prompt_text = Text(text="", position=(-0.30, -0.30), scale=0.72, color=color.cyan, enabled=False)

state = {
    "in_menu": True,
    "paused": False,
    "game_active": False,
    "game_over": False,
    "help_open": False,
    "score": 0.0,
    "repairs": 0,
    "stability": 100.0,
    "time_left": 60.0,
    "next_fault": 3.0,
    "time_of_day": 12.0,
    "wind_speed": 10.0,
    "city_load": 70.0,
    "battery_soc": 75.0,
    "tracker_mode": "AUTO",
    "tracker_azimuth": 180.0,
    "tracker_tilt": 55.0,
    "tracker_controls_near": False,
    "next_solar_fault": 20.0,
    "house_load_kw": 1.8,
    "house_battery_kwh": 6.0,
    "house_battery_capacity_kwh": 8.0,
    "house_grid_energy_kwh": 0.0,
    "house_saved_kwh": 0.0,
    "house_bill_saved_pkr": 0.0,
    "fixed_energy_kwh": 0.0,
    "tracker_energy_kwh": 0.0,
    "electricity_rate_pkr": 65.0,  # illustrative household tariff for the learning simulation
    "auto_cycle": True,
    "cam_mode": "1",
    "cam_zoom": 1.0,
    "in_vehicle": False,
    "vehicle_speed": 0.0,
    "vy": 0.0,
    "on_ground": True,
    "walk_phase": 0.0,
    "menu_cam_angle": 0.0,
}

FIXED_PANEL_AZIMUTH = 180.0
FIXED_PANEL_TILT = 55.0


def set_tracker_angles(azimuth, tilt):
    state["tracker_azimuth"] = azimuth % 360.0
    state["tracker_tilt"] = max(0.0, min(90.0, tilt))
    shared_rotation = Vec3(-state["tracker_tilt"], state["tracker_azimuth"], 0)
    for panel in solar_panels:
        panel.rotation = shared_rotation


def panel_normal(azimuth, tilt):
    az = math.radians(azimuth)
    elevation = math.radians(tilt)
    return Vec3(math.sin(az) * math.cos(elevation), math.sin(elevation),
                math.cos(az) * math.cos(elevation)).normalized()


def panel_efficiency(azimuth, tilt, sun_direction):
    cosine = max(-1.0, min(1.0, panel_normal(azimuth, tilt).dot(sun_direction)))
    error = math.degrees(math.acos(cosine))
    return max(0.0, cosine), error


def inject_solar_fault(kind=None):
    if solar_fault["kind"] is not None:
        return
    solar_fault["kind"] = kind or random.choice(("actuator", "sensor"))
    solar_fault["timer"] = 0.0
    stations["solar"]["beacon"].color = color.red
    grid_lines["solar"].color = color.red


def enter_service_vehicle():
    state["in_vehicle"] = True
    state["vehicle_speed"] = 0.0
    player.position = service_vehicle.position
    player.enabled = False
    help_text.text = DRIVE_HELP_TEXT
    solar_prompt_text.enabled = False


def exit_service_vehicle():
    state["in_vehicle"] = False
    state["vehicle_speed"] = 0.0
    player.enabled = True
    heading = math.radians(service_vehicle.rotation_y)
    side = Vec3(math.cos(heading), 0, -math.sin(heading))
    player.position = service_vehicle.position + side * 2.2
    player.rotation_y = service_vehicle.rotation_y
    player.y = 0
    state["on_ground"] = True
    help_text.text = WALK_HELP_TEXT


def toggle_help():
    state["help_open"] = not state["help_open"]
    help_parent.enabled = state["help_open"]
    help_button.enabled = not state["help_open"]


# Controls guide can be opened from the menu, gameplay, pause, or game-over screen.
help_parent = Entity(parent=camera.ui, enabled=False)
help_dim = Entity(parent=help_parent, model="quad", position=(0, 0, 0.3), scale=(2.5, 2.5), color=color.rgba32(0, 0, 0, 190))
help_card = Entity(parent=help_parent, model="quad", position=(0, 0, -0.2), scale=(1.24, 1.48), color=color.rgba32(12, 23, 43, 250))
help_title = Text(parent=help_parent, text="HOW TO PLAY", position=(0, 0.59, -0.3), origin=(0, 0), scale=1.8, color=color.cyan)
help_guide = Text(
    parent=help_parent,
    text=(
        "ON FOOT  WASD/arrows move | Shift sprint | Space jump\n"
        "E  Interact with nearby power faults; enter or exit the car\n"
        "DRIVE  W accelerate | S brake/reverse | A/D steer | Space handbrake\n"
        "SOLAR  Stand by array: M auto/manual | Z/X azimuth | C/V tilt\n"
        "FAULTS  G solar fault | F grid fault | E repair when close\n"
        "GRID  U/J wind speed | [/] city load | 7/8 home load\n"
        "TIME  O/L change Sun time | T toggle automatic day cycle\n"
        "VIEW  1 follow | 2 city overview | 3 front | 4 top map\n"
        "ZOOM  Mouse wheel or +/-\n"
        "MISSION  Repair faults quickly to protect grid stability\n"
        "MENU  Enter/Space starts; Start Mission is timed, Free Explore is practice\n"
        "PAUSE  P or Esc | HELP  F1 or the Help button"
    ),
    position=(-0.56, 0.42, -0.3),
    scale=0.73,
    color=color.white,
    line_height=1.25,
)
help_close_button = Button(parent=help_parent, text="CLOSE  [F1 / ESC]", position=(0, -0.61, -0.4), scale=(0.32, 0.065), color=color.azure, highlight_color=color.cyan, text_color=color.white, on_click=toggle_help)
help_button = Button(parent=camera.ui, text="HELP  [F1]", position=(0.86, 0.92, -0.15), scale=(0.18, 0.065), color=color.azure, highlight_color=color.cyan, text_color=color.white, on_click=toggle_help)


# --- STYLED MAIN MENU (Cinematic Title Backdrop) ---
menu_parent = Entity(parent=camera.ui, enabled=True)
menu_card = Entity(parent=menu_parent, model="quad", scale=(0.78, 0.68), position=(0, 0.04, 0.1), color=color.rgba32(10, 18, 38, 225))
menu_title = Text(parent=menu_parent, text="SMARTGRID 3D", position=(0, 0.27, -0.05), origin=(0, 0), scale=2.8, color=color.cyan)
menu_sub = Text(parent=menu_parent, text="Open-World Solar Tracking & Microgrid Engineer", position=(0, 0.19, -0.05), origin=(0, 0), scale=1.15, color=color.light_gray)
menu_desc = Text(
    parent=menu_parent,
    text="Track the Sun, compare fixed and moving panels, and learn\nhow better alignment can cut household grid imports. Drive the\ncity service car, exit to repair faults, and keep power running.",
    position=(0, 0.08, -0.05),
    origin=(0, 0),
    scale=0.88,
    color=color.white,
)

def launch_mode(arcade=True):
    state["in_menu"] = False
    state["paused"] = False
    state["game_active"] = arcade
    state["game_over"] = False
    state["help_open"] = False
    help_parent.enabled = False
    help_button.enabled = True
    state["score"] = 0.0
    state["repairs"] = 0
    state["stability"] = 100.0
    state["time_left"] = 60.0
    state["next_fault"] = 2.5
    state["next_solar_fault"] = 18.0
    solar_fault["kind"] = None
    state["tracker_mode"] = "AUTO"
    state["cam_mode"] = "1"
    state["cam_zoom"] = 1.0
    state["in_vehicle"] = False
    state["vehicle_speed"] = 0.0
    service_vehicle.position = Vec3(0, 0, 12)
    service_vehicle.rotation_y = 180
    service_vehicle.enabled = True
    player.enabled = True
    help_text.text = WALK_HELP_TEXT
    vehicle_prompt_text.enabled = False
    set_tracker_angles(180.0, 55.0)
    state["house_battery_kwh"] = 6.0
    state["house_grid_energy_kwh"] = 0.0
    state["house_saved_kwh"] = 0.0
    state["house_bill_saved_pkr"] = 0.0
    state["fixed_energy_kwh"] = 0.0
    state["tracker_energy_kwh"] = 0.0
    player.position = Vec3(-3.0, 0, 12)
    for name, st in stations.items():
        st["fault"] = False
        st["beacon"].color = st["ok_color"]
        grid_lines[name].color = st["ok_color"]
    substation_led.color = color.green
    state["cam_mode"] = "1"
    state["cam_zoom"] = 1.0
    camera.position = player.position + Vec3(0, 6.5, -11.5)
    camera.look_at(player.position + Vec3(0, 1.5, 0))
    camera.rotation_z = 0
    menu_parent.enabled = False
    pause_parent.enabled = False
    gameover_parent.enabled = False
    hud_background.enabled = True
    hud_text.enabled = True
    help_background.enabled = True
    help_text.enabled = True

def start_game_action():
    launch_mode(arcade=True)

def start_explore_action():
    launch_mode(arcade=False)

def quit_action():
    application.quit()

btn_start = Button(parent=menu_parent, text="START MISSION (60s)", position=(0, -0.04, -0.05), scale=(0.38, 0.07), color=color.azure, highlight_color=color.cyan, text_color=color.white, on_click=start_game_action)
btn_explore = Button(parent=menu_parent, text="FREE EXPLORE / DEMO", position=(0, -0.13, -0.05), scale=(0.38, 0.07), color=color.rgb32(16, 185, 129), highlight_color=color.rgb32(52, 211, 153), text_color=color.white, on_click=start_explore_action)
btn_quit = Button(parent=menu_parent, text="QUIT TO DESKTOP", position=(0, -0.22, -0.05), scale=(0.38, 0.07), color=color.rgb32(51, 65, 85), highlight_color=color.rgb32(71, 85, 105), text_color=color.white, on_click=quit_action)

# --- PAUSE MENU UI ---
pause_parent = Entity(parent=camera.ui, enabled=False)
pause_bg = Entity(parent=pause_parent, model="quad", scale=(2.5, 2.5), position=(0, 0, 0.2), color=color.rgba32(0, 0, 0, 185))
pause_card = Entity(parent=pause_parent, model="quad", scale=(0.56, 0.46), position=(0, 0.04, 0.1), color=color.rgba32(15, 23, 42, 235))
pause_title = Text(parent=pause_parent, text="MISSION PAUSED", position=(0, 0.18, -0.05), origin=(0, 0), scale=2.2, color=color.yellow)

def resume_action():
    state["paused"] = False
    pause_parent.enabled = False

def return_menu_action():
    if state["in_vehicle"]:
        exit_service_vehicle()
    state["paused"] = False
    state["in_menu"] = True
    state["game_active"] = False
    pause_parent.enabled = False
    gameover_parent.enabled = False
    menu_parent.enabled = True
    hud_background.enabled = False
    hud_text.enabled = False
    help_background.enabled = False
    help_text.enabled = False
    prompt_text.enabled = False
    solar_prompt_text.enabled = False
    vehicle_prompt_text.enabled = False

btn_resume = Button(parent=pause_parent, text="RESUME MISSION", position=(0, 0.04, -0.05), scale=(0.34, 0.07), color=color.azure, highlight_color=color.cyan, text_color=color.white, on_click=resume_action)
btn_menu = Button(parent=pause_parent, text="RETURN TO MENU", position=(0, -0.06, -0.05), scale=(0.34, 0.07), color=color.rgb32(51, 65, 85), highlight_color=color.rgb32(71, 85, 105), text_color=color.white, on_click=return_menu_action)

# --- GAME OVER / MISSION COMPLETE UI ---
gameover_parent = Entity(parent=camera.ui, enabled=False)
gameover_bg = Entity(parent=gameover_parent, model="quad", scale=(2.5, 2.5), position=(0, 0, 0.2), color=color.rgba32(0, 0, 0, 190))
gameover_card = Entity(parent=gameover_parent, model="quad", scale=(0.62, 0.50), position=(0, 0.04, 0.1), color=color.rgba32(15, 23, 42, 240))
gameover_title = Text(parent=gameover_parent, text="SHIFT COMPLETE", position=(0, 0.20, -0.05), origin=(0, 0), scale=2.2, color=color.cyan)
gameover_stats = Text(parent=gameover_parent, text="", position=(0, 0.10, -0.05), origin=(0, 0), scale=1.05, color=color.white)
btn_retry = Button(parent=gameover_parent, text="PLAY AGAIN", position=(0, -0.02, -0.05), scale=(0.34, 0.07), color=color.azure, highlight_color=color.cyan, text_color=color.white, on_click=start_game_action)
btn_go_menu = Button(parent=gameover_parent, text="MAIN MENU", position=(0, -0.12, -0.05), scale=(0.34, 0.07), color=color.rgb32(51, 65, 85), highlight_color=color.rgb32(71, 85, 105), text_color=color.white, on_click=return_menu_action)

def toggle_pause():
    if not state["in_menu"]:
        state["paused"] = not state["paused"]
        pause_parent.enabled = state["paused"]

def input(key):
    if key == "f1":
        toggle_help()
        return
    if state["help_open"]:
        if key == "escape":
            toggle_help()
        return
    if state["in_menu"] and key in ("enter", "space"):
        start_game_action()
        return
    if key in ("escape", "p"):
        toggle_pause()
    
    if state["in_menu"] or state["paused"]:
        return

    if key == "t":
        state["auto_cycle"] = not state["auto_cycle"]
    elif key == "m":
        if not state["in_vehicle"] and (player.position - solar_control_pos).length() < 9.0:
            if state["tracker_mode"] == "AUTO":
                state["tracker_mode"] = "MANUAL"
                # Keep the current physical orientation when entering manual control.
            else:
                state["tracker_mode"] = "AUTO"
        else:
            solar_prompt_text.text = "Walk up to the solar array to operate its tracker."
            solar_prompt_text.enabled = True
    elif key in ("z", "x", "c", "v"):
        if (not state["in_vehicle"] and state["tracker_mode"] == "MANUAL" and solar_fault["kind"] != "actuator"
                and (player.position - solar_control_pos).length() < 9.0):
            if key == "z":
                set_tracker_angles(state["tracker_azimuth"] - 5.0, state["tracker_tilt"])
            elif key == "x":
                set_tracker_angles(state["tracker_azimuth"] + 5.0, state["tracker_tilt"])
            elif key == "c":
                set_tracker_angles(state["tracker_azimuth"], state["tracker_tilt"] - 5.0)
            else:
                set_tracker_angles(state["tracker_azimuth"], state["tracker_tilt"] + 5.0)
    elif key in ("7", "8"):
        state["house_load_kw"] = max(0.5, min(5.0, state["house_load_kw"] + (0.2 if key == "8" else -0.2)))
    elif key == "g":
        inject_solar_fault()
    elif key in ("1", "2", "3", "4"):
        state["cam_mode"] = key
    elif key == "[":
        state["city_load"] = max(20.0, state["city_load"] - 10.0)
    elif key == "]":
        state["city_load"] = min(150.0, state["city_load"] + 10.0)
    elif key == "u":
        state["wind_speed"] = min(25.0, state["wind_speed"] + 2.0)
    elif key == "j":
        state["wind_speed"] = max(0.0, state["wind_speed"] - 2.0)
    elif key == "o":
        state["auto_cycle"] = False
        state["time_of_day"] = (state["time_of_day"] + 1.0) % 24.0
    elif key == "l":
        state["auto_cycle"] = False
        state["time_of_day"] = (state["time_of_day"] - 1.0) % 24.0
    elif key == "f":
        name = random.choice(list(stations.keys()))
        stations[name]["fault"] = True
        stations[name]["beacon"].color = color.red
        grid_lines[name].color = color.red
        substation_led.color = color.red
    elif key in ("scroll up", "=", "+"):
        state["cam_zoom"] = max(0.45, state["cam_zoom"] - 0.12)
    elif key in ("scroll down", "-"):
        state["cam_zoom"] = min(2.5, state["cam_zoom"] + 0.12)
    elif key == "space" and state["on_ground"] and not state["in_vehicle"]:
        state["vy"] = 8.0
        state["on_ground"] = False
    elif key == "e":
        if state["in_vehicle"]:
            exit_service_vehicle()
            return
        if (player.position - service_vehicle.position).length() < 3.7:
            enter_service_vehicle()
            return
        for name, st in stations.items():
            if st["fault"] and (player.position - st["pos"]).length() < 4.0:
                st["fault"] = False
                st["beacon"].color = st["ok_color"]
                grid_lines[name].color = st["ok_color"]
                state["repairs"] += 1
                state["score"] += 200
        if solar_fault["kind"] and (player.position - solar_control_pos).length() < 9.0:
            solar_fault["kind"] = None
            stations["solar"]["beacon"].color = color.red if stations["solar"]["fault"] else stations["solar"]["ok_color"]
            if not stations["solar"]["fault"]:
                grid_lines["solar"].color = stations["solar"]["ok_color"]
            state["repairs"] += 1
            state["score"] += 250
            state["next_solar_fault"] = random.uniform(18.0, 25.0)
        if not any(s["fault"] for s in stations.values()):
            substation_led.color = color.green

def update_city_traffic(dt):
    for traffic in city_traffic:
        traffic["car"].x += traffic["direction"] * traffic["speed"] * dt
        if traffic["car"].x > 43:
            traffic["car"].x = -43
        elif traffic["car"].x < -43:
            traffic["car"].x = 43


def update():
    dt = time.dt

    # When in Main Menu: provide smooth slow 360-degree cinematic camera pan around the city!
    if state["in_menu"]:
        update_city_traffic(dt)
        state["menu_cam_angle"] += dt * 0.25
        cam_x = 45.0 * math.cos(state["menu_cam_angle"])
        cam_z = 45.0 * math.sin(state["menu_cam_angle"])
        camera.position = Vec3(cam_x, 18.0, cam_z)
        camera.look_at(Vec3(0, 3.0, 0))
        camera.rotation_z = 0
        # Keep turbines gently rotating in menu
        for r in turbines:
            r.rotation_z += 60 * dt
        return

    if state["paused"] or state["game_over"] or state["help_open"]:
        return

    update_city_traffic(dt)

    # Sun Orbit & Dynamic Lighting
    if state["auto_cycle"]:
        state["time_of_day"] = (state["time_of_day"] + dt * 0.6) % 24.0
    theta = ((state["time_of_day"] - 6.0) / 24.0) * math.pi * 2.0
    sun_x = 34.0 * math.cos(theta)
    sun_y = 34.0 * math.sin(theta)
    sun_sphere.position = Vec3(sun_x, sun_y, -10)
    sun_sphere.enabled = sun_y > -3.0
    # Keep the Sun physically below the flat town plane at night. Its light is
    # disabled there so it cannot illuminate rooftops or cast daytime shadows.
    sun_light.position = Vec3(sun_x, sun_y, -10)
    sun_light.look_at(Vec3(0, 0, 0))
    sun_is_up = sun_y > 0.0
    sun_light.enabled = sun_y > 0.0
    night_shadow_light.enabled = not sun_is_up

    day_factor = max(0.0, min(1.0, sun_y / 34.0))
    # Blend through a warm dusk palette instead of snapping between day and night.
    dusk_factor = max(0.0, 1.0 - abs(sun_y) / 10.0)
    sky_r = int(8 + 54 * day_factor + 82 * dusk_factor)
    sky_g = int(14 + 96 * day_factor + 32 * dusk_factor)
    sky_b = int(29 + 135 * day_factor + 18 * dusk_factor)
    sky.color = color.rgb32(sky_r, sky_g, sky_b)
    is_day = sun_y > 0
    night_factor = max(0.0, min(1.0, -sun_y / 18.0))
    window_color = color.rgb32(255, 214, 124) if not is_day else color.rgb32(87, 139, 158)
    for w in windows:
        w.color = window_color
    lamp_on = night_factor > 0.08
    lamp_color = color.rgb32(255, 201, 103) if lamp_on else color.rgb32(168, 177, 180)
    ambient.color = color.rgba32(
        int(48 + 50 * day_factor),
        int(58 + 52 * day_factor),
        int(75 + 50 * day_factor),
        255,
    )
    for lamp in street_lamps:
        lamp.color = lamp_color
    for source in street_light_sources:
        source.enabled = lamp_on
    for tree in trees:
        tree.color = color.rgb32(36, 73, 54) if night_factor > 0.15 else color.rgb32(49, 105, 69)
    # At full night the warm streetlight rig is the active shadow source.
    night_shadow_light.color = color.rgb32(255, 177, 102) if lamp_on else color.rgba32(0, 0, 0, 0)

    # Solar learning lab: angle error drives a cosine-law efficiency model.
    solar_control_near = (not state["in_vehicle"] and (player.position - solar_control_pos).length() < 9.0)
    state["tracker_controls_near"] = solar_control_near
    if solar_control_near:
        mode_label = "AUTO" if state["tracker_mode"] == "AUTO" else "MANUAL"
        issue = f" | FAULT: {solar_fault['kind'].upper()} - E to repair" if solar_fault["kind"] else ""
        solar_prompt_text.text = f"ARRAY {mode_label}{issue} | M mode | Z/X azimuth | C/V tilt"
        solar_prompt_text.enabled = True
    elif solar_fault["kind"] and not state["in_vehicle"]:
        solar_prompt_text.text = f"SOLAR {solar_fault['kind'].upper()} FAULT: go to the solar array and press E"
        solar_prompt_text.enabled = True
    else:
        solar_prompt_text.enabled = False

    fixed_azimuth = FIXED_PANEL_AZIMUTH
    fixed_tilt = FIXED_PANEL_TILT
    fixed_eff = 0.0
    tracker_eff = 0.0
    tracker_error = 180.0
    if is_day:
        # Compare the array against a fixed-angle reference at the same location.
        tracker_direction = (sun_sphere.position - solar_array_center).normalized()
        fixed_eff, _ = panel_efficiency(fixed_azimuth, fixed_tilt, tracker_direction)
        target_azimuth = math.degrees(math.atan2(tracker_direction.x, tracker_direction.z))
        target_tilt = math.degrees(math.atan2(tracker_direction.y, math.sqrt(tracker_direction.x ** 2 + tracker_direction.z ** 2)))
        if state["tracker_mode"] == "AUTO" and solar_fault["kind"] != "actuator":
            if solar_fault["kind"] == "sensor":
                target_azimuth += 24.0
                target_tilt = max(0.0, target_tilt - 12.0)
            set_tracker_angles(target_azimuth, target_tilt)
        tracker_eff, tracker_error = panel_efficiency(
            state["tracker_azimuth"], state["tracker_tilt"], tracker_direction
        )
    elif state["tracker_mode"] == "AUTO" and solar_fault["kind"] != "actuator":
        # Park horizontal after sunset; no solar energy is credited below the horizon.
        set_tracker_angles(0.0, 90.0)

    solar_metrics["fixed_eff"] = fixed_eff
    solar_metrics["tracker_eff"] = tracker_eff
    solar_metrics["tracker_error"] = tracker_error
    solar_metrics["fixed_kw"] = solar_panel_capacity_kw * day_factor * fixed_eff
    solar_metrics["tracker_kw"] = solar_panel_capacity_kw * day_factor * tracker_eff

    for r in turbines:
        r.rotation_z += 120 * dt

    # On-foot movement or service-car driving.
    if state["in_vehicle"]:
        speed = state["vehicle_speed"]
        if held_keys["space"]:
            speed = max(0.0, speed - 28.0 * dt) if speed > 0 else min(0.0, speed + 28.0 * dt)
        elif held_keys["w"] or held_keys["up arrow"]:
            speed = min(24.0, speed + 10.0 * dt) if speed >= 0 else min(0.0, speed + 14.0 * dt)
        elif held_keys["s"] or held_keys["down arrow"]:
            speed = max(0.0, speed - 18.0 * dt) if speed > 0 else max(-8.0, speed - 6.0 * dt)
        elif speed > 0:
            speed = max(0.0, speed - 3.2 * dt)
        elif speed < 0:
            speed = min(0.0, speed + 3.2 * dt)
        state["vehicle_speed"] = speed

        steering = (held_keys["d"] or held_keys["right arrow"]) - (held_keys["a"] or held_keys["left arrow"])
        if abs(speed) > 0.35:
            turn_rate = 76.0 * min(1.0, abs(speed) / 5.0) * dt * (1 if speed > 0 else -1)
            service_vehicle.rotation_y += steering * turn_rate
        heading = math.radians(service_vehicle.rotation_y)
        forward = Vec3(math.sin(heading), 0, math.cos(heading))
        service_vehicle.position += forward * speed * dt
        service_vehicle.x = max(-42, min(42, service_vehicle.x))
        service_vehicle.z = max(-42, min(42, service_vehicle.z))
        player.position = service_vehicle.position
        player.rotation_y = service_vehicle.rotation_y
    else:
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

        # Jump & gravity apply only while the engineer is on foot.
        state["vy"] -= 20.0 * dt
        player.y += state["vy"] * dt
        if player.y <= 0:
            player.y = 0
            state["vy"] = 0
            state["on_ground"] = True

    # Context prompts change with proximity and whether the player is driving.
    near_fault = (not state["in_vehicle"] and
                  any(st["fault"] and (player.position - st["pos"]).length() < 4.0 for st in stations.values()))
    prompt_text.enabled = near_fault
    if state["in_vehicle"]:
        vehicle_prompt_text.text = "W/S drive or reverse | A/D steer | Space handbrake | E exit"
        vehicle_prompt_text.enabled = True
    elif (player.position - service_vehicle.position).length() < 4.0:
        vehicle_prompt_text.text = "Press E to enter the service car"
        vehicle_prompt_text.enabled = True
    else:
        vehicle_prompt_text.enabled = False

    # Gameplay Loop
    if state["game_active"] and not state["game_over"]:
        state["time_left"] = max(0.0, state["time_left"] - dt)
        state["next_fault"] -= dt
        state["next_solar_fault"] -= dt
        if state["next_solar_fault"] <= 0 and solar_fault["kind"] is None:
            inject_solar_fault()
            state["next_solar_fault"] = 9999.0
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
            gameover_title.text = "CITY BLACKOUT!" if state["stability"] <= 0 else "SHIFT COMPLETE!"
            gameover_title.color = color.red if state["stability"] <= 0 else color.cyan
            gameover_stats.text = f"Score: {int(state['score'])}  |  Repairs: {state['repairs']}  |  Stability: {state['stability']:.0f}%"
            gameover_parent.enabled = True
            prompt_text.enabled = False
            solar_prompt_text.enabled = False
            vehicle_prompt_text.enabled = False

    # Household solar, battery and WAPDA import: game time advances with the Sun cycle.
    solar_online = not stations["solar"]["fault"]
    solar_kw = 0.0 if (not solar_online or not is_day) else city_solar_capacity_kw * day_factor * solar_metrics["tracker_eff"]
    wind_kw = 0.0 if stations["wind"]["fault"] else min(85.0, (state["wind_speed"] ** 1.4) * 0.95)
    total_supply = solar_kw + wind_kw
    net_kw = total_supply - state["city_load"]
    state["battery_soc"] = max(0.0, min(100.0, state["battery_soc"] + (net_kw / 120.0) * dt * 15.0))

    house_solar_kw = 0.0 if not is_day else solar_metrics["tracker_kw"]
    solar_metrics["home_solar_kw"] = house_solar_kw
    game_hours = max(0.0, dt * 0.6)
    state["fixed_energy_kwh"] += solar_metrics["fixed_kw"] * game_hours
    state["tracker_energy_kwh"] += solar_metrics["tracker_kw"] * game_hours
    house_load_kw = state["house_load_kw"]
    battery_capacity = state["house_battery_capacity_kwh"]
    solar_surplus = max(0.0, house_solar_kw - house_load_kw)
    battery_charge_kwh = min(solar_surplus * game_hours, battery_capacity - state["house_battery_kwh"])
    state["house_battery_kwh"] += battery_charge_kwh
    house_deficit_kwh = max(0.0, house_load_kw - house_solar_kw) * game_hours
    battery_discharge_kwh = min(house_deficit_kwh, state["house_battery_kwh"])
    state["house_battery_kwh"] -= battery_discharge_kwh
    battery_support_kw = battery_discharge_kwh / game_hours if game_hours > 1e-8 else 0.0
    house_grid_kw = max(0.0, house_load_kw - house_solar_kw - battery_support_kw)
    solar_served_load_kw = min(house_load_kw, house_solar_kw)
    household_saved_kwh = max(0.0, solar_served_load_kw + battery_support_kw) * game_hours
    state["house_saved_kwh"] += household_saved_kwh
    state["house_grid_energy_kwh"] += house_grid_kw * game_hours
    state["house_bill_saved_pkr"] += household_saved_kwh * state["electricity_rate_pkr"]
    solar_metrics["home_grid_kw"] = house_grid_kw
    state["house_battery_soc"] = 100.0 * state["house_battery_kwh"] / battery_capacity

    # Smooth Responsive Camera Views (upright world orientation, zero roll)
    z = state["cam_zoom"]
    smooth = min(1.0, dt * 8.0)
    if state["cam_mode"] == "1":
        if state["in_vehicle"]:
            heading = math.radians(service_vehicle.rotation_y)
            forward = Vec3(math.sin(heading), 0, math.cos(heading))
            target_pos = service_vehicle.position - forward * (11.5 * z) + Vec3(0, 6.5 * z, 0)
            look_target = service_vehicle.position + forward * 3.0 + Vec3(0, 1.5, 0)
        else:
            target_pos = player.position + Vec3(0, 6.5, -11.5) * z
            look_target = player.position + Vec3(0, 1.5, 0)
        camera.position = lerp(camera.position, target_pos, smooth)
        camera.look_at(look_target)
        camera.rotation_z = 0
    elif state["cam_mode"] == "2":
        # Fixed showcase camera: explicit Euler rotation prevents Panda3D look_at roll.
        target_pos = Vec3(0, 14, -68) * z
        camera.position = lerp(camera.position, target_pos, smooth)
        camera.rotation = Vec3(7, 0, 0)
    elif state["cam_mode"] == "3":
        target_pos = Vec3(0, 6, -34) * z
        camera.position = lerp(camera.position, target_pos, smooth)
        camera.rotation = Vec3(5, 0, 0)
    elif state["cam_mode"] == "4":
        target_pos = Vec3(0, 48 * z, -0.1)
        camera.position = lerp(camera.position, target_pos, smooth)
        camera.rotation = Vec3(90, 0, 0)

    view_names = {"1": "Follow", "2": "Sun & Town", "3": "Front", "4": "Top Grid"}
    if state["game_active"]:
        fault_count = sum(1 for station in stations.values() if station["fault"])
        status = f"MISSION | {state['time_left']:.0f}s | SCORE {int(state['score'])}"
        if state["in_vehicle"]:
            status += f" | DRIVE {abs(state['vehicle_speed']) * 3.6:.0f} km/h"
        hud_background.scale_y = 0.54
        hud_background.y = 0.70
        hud_text.text = (
            f"{status}\n"
            f"STABILITY {state['stability']:.0f}% | ACTIVE FAULTS {fault_count}\n"
            f"VIEW {state['cam_mode']} {view_names[state['cam_mode']]} | BATTERY {state['battery_soc']:.0f}%\n"
            f"CITY LOAD {state['city_load']:.0f}kW | SUPPLY {total_supply:.0f}kW | BALANCE {net_kw:+.0f}kW\n"
            f"TRACKER {solar_metrics['tracker_eff'] * 100:.0f}% | PV {solar_metrics['tracker_kw']:.1f}kW | FIXED {solar_metrics['fixed_kw']:.1f}kW\n"
            f"HOME LOAD {house_load_kw:.1f}kW | PV {solar_metrics['home_solar_kw']:.1f} | GRID {solar_metrics['home_grid_kw']:.1f}kW"
        )
    else:
        status = "GAME OVER" if state["game_over"] else "EXPLORE MODE"
        if state["in_vehicle"]:
            status = f"DRIVING {abs(state['vehicle_speed']) * 3.6:.0f} km/h | {status}"
        hud_background.scale_y = 0.44
        hud_background.y = 0.76
        hud_text.text = (
            f"{status}\n"
            f"VIEW {state['cam_mode']} {view_names[state['cam_mode']]} | 1-4 change view\n"
            f"CITY {total_supply:.0f}kW | PV {solar_kw:.0f} | WIND {wind_kw:.0f}\n"
            f"TRACKER {solar_metrics['tracker_eff'] * 100:.0f}% | {solar_metrics['tracker_kw']:.1f}kW | FIXED {solar_metrics['fixed_kw']:.1f}kW\n"
            f"HOME PV {solar_metrics['home_solar_kw']:.1f} | GRID {solar_metrics['home_grid_kw']:.1f}kW | SAVED Rs {state['house_bill_saved_pkr']:.0f}"
        )

# Recalculate the night shadow camera after the complete town has been built.
night_shadow_light.update_bounds()

app.run()
