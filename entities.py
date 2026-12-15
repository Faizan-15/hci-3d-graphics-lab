import math
from vpython import box, color, cylinder, distant_light, label, sphere, vector


def build_entities():
    """Create the orbiting Sun, solar panels, wind turbines, and 3D energy meters."""
    # 1. Orbiting Sun + dynamic directional light
    sun = sphere(
        pos=vector(0, 18, 0),
        radius=1.5,
        color=color.yellow,
        emissive=True,
    )
    sun_light = distant_light(direction=vector(0, 1, 0), color=color.white)

    # 2. Solar Panel Array (connects to solar line at x=-10, z=4)
    solar_panels = []
    for x_pos in (-12, -8):
        mount = cylinder(
            pos=vector(x_pos, 0, 4),
            axis=vector(0, 1.4, 0),
            radius=0.18,
            color=color.gray(0.6),
        )
        panel = box(
            pos=vector(x_pos, 1.5, 4),
            size=vector(2.6, 0.12, 1.8),
            color=vector(0.05, 0.25, 0.65),
        )
        solar_panels.append({"mount": mount, "panel": panel})

    # 3. Wind Turbines (connects to wind line at x=-10, z=-6)
    turbines = []
    for x_pos in (-12, -8):
        tower = cylinder(
            pos=vector(x_pos, 0, -6),
            axis=vector(0, 5.5, 0),
            radius=0.22,
            color=color.gray(0.75),
        )
        hub = sphere(
            pos=vector(x_pos, 5.6, -5.75),
            radius=0.35,
            color=color.white,
        )
        blades = []
        for angle_deg in (0, 120, 240):
            rad = math.radians(angle_deg)
            blade_dir = vector(math.cos(rad), math.sin(rad), 0)
            blade = box(
                pos=hub.pos + blade_dir * 1.15,
                axis=blade_dir,
                size=vector(2.2, 0.22, 0.06),
                color=color.white,
            )
            blades.append(blade)
        turbines.append({"tower": tower, "hub": hub, "blades": blades})

    # 4. 3D Energy Bar Meters (widely spaced so labels never overlap)
    meter_specs = [
        ("solar", vector(4.0, 0, 10.5), color.yellow),
        ("wind", vector(7.4, 0, 10.5), color.cyan),
        ("load", vector(10.8, 0, 10.5), color.orange),
        ("battery", vector(14.2, 0, 10.5), color.green),
    ]
    meters = {}
    for name, pos, col in meter_specs:
        meters[name] = cylinder(
            pos=pos,
            axis=vector(0, 2.0, 0),
            radius=0.45,
            color=col,
            emissive=True,
        )
        label(
            pos=pos + vector(0, -0.55, 0.9),
            text=name.upper(),
            height=9,
            box=False,
            opacity=0,
            color=col,
        )

    # 5. Animated power-flow pulses along transmission lines
    pulses = {
        "solar": sphere(pos=vector(-10, 0.25, 4), radius=0.24, color=color.yellow, emissive=True),
        "wind": sphere(pos=vector(-10, 0.25, -6), radius=0.24, color=color.cyan, emissive=True),
        "city": sphere(pos=vector(1.7, 1.0, 4), radius=0.26, color=color.green, emissive=True),
    }

    # 6. Player-controlled 3D Maintenance Drone (WASD + Space to repair)
    drone = sphere(
        pos=vector(0, 3.2, 8),
        radius=0.55,
        color=vector(0.2, 0.85, 1.0),
        emissive=True,
    )

    return {
        "sun": sun,
        "sun_light": sun_light,
        "solar_panels": solar_panels,
        "turbines": turbines,
        "meters": meters,
        "pulses": pulses,
        "drone": drone,
    }
