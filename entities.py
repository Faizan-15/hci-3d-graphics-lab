import math
from vpython import box, color, cylinder, distant_light, label, ring, sphere, vector


def build_entities():
    """Create the Sun, solar arrays, turbines, meters, energy orbs, hazards, and player drone rig."""
    # 1. Orbiting Sun + dynamic directional light
    sun = sphere(
        pos=vector(0, 22, -2),
        radius=1.8,
        color=color.yellow,
        emissive=True,
    )
    sun_light = distant_light(direction=vector(0, 1, 0), color=color.white)

    # 2. Solar Panel Arrays
    solar_panels = []
    for x_pos in (-13, -8):
        mount = cylinder(
            pos=vector(x_pos, 0, 4),
            axis=vector(0, 1.4, 0),
            radius=0.18,
            color=color.gray(0.6),
        )
        panel = box(
            pos=vector(x_pos, 1.5, 4),
            size=vector(2.8, 0.12, 1.8),
            color=vector(0.06, 0.3, 0.75),
        )
        solar_panels.append({"mount": mount, "panel": panel})

    # 3. Wind Turbines
    turbines = []
    for x_pos in (-13, -8):
        tower = cylinder(
            pos=vector(x_pos, 0, -6),
            axis=vector(0, 5.8, 0),
            radius=0.22,
            color=color.gray(0.75),
        )
        hub = sphere(
            pos=vector(x_pos, 5.9, -5.75),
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

    # 4. 3D Energy Bar Meters
    meter_specs = [
        ("solar", vector(4.0, 0, 11.0), color.yellow),
        ("wind", vector(7.4, 0, 11.0), color.cyan),
        ("load", vector(10.8, 0, 11.0), color.orange),
        ("battery", vector(14.2, 0, 11.0), color.green),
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

    # 6. Detailed Multi-Part Player Drone Rig
    drone_hub = sphere(
        pos=vector(0, 3.2, 8),
        radius=0.55,
        color=vector(0.1, 0.8, 1.0),
        emissive=True,
        make_trail=True,
        trail_type="curve",
        retain=120,
        trail_color=vector(0.2, 0.9, 1.0),
    )
    drone_ring = ring(
        pos=drone_hub.pos,
        axis=vector(0, 1, 0),
        radius=0.9,
        thickness=0.08,
        color=color.white,
        emissive=True,
    )
    drone_headlight = sphere(
        pos=drone_hub.pos + vector(0, 0, -0.6),
        radius=0.18,
        color=color.yellow,
        emissive=True,
    )
    drone_arm1 = cylinder(
        pos=drone_hub.pos - vector(0.8, 0, 0),
        axis=vector(1.6, 0, 0),
        radius=0.07,
        color=color.gray(0.5),
    )
    drone_arm2 = cylinder(
        pos=drone_hub.pos - vector(0, 0, 0.8),
        axis=vector(0, 0, 1.6),
        radius=0.07,
        color=color.gray(0.5),
    )
    drone_rig = {
        "hub": drone_hub,
        "ring": drone_ring,
        "headlight": drone_headlight,
        "arm1": drone_arm1,
        "arm2": drone_arm2,
    }

    # 7. Collectible Floating Plasma / Energy Orbs (Temple Run coin style)
    # 5 glowing collectible items with halo rings
    orb_spawn_points = [
        vector(-5.0, 2.8, 1.0),
        vector(-8.5, 3.5, -1.5),
        vector(3.0, 2.6, -2.0),
        vector(7.5, 4.0, 6.0),
        vector(-2.0, 3.0, 6.5),
    ]
    orbs = []
    for i, pt in enumerate(orb_spawn_points):
        core = sphere(
            pos=pt,
            radius=0.38,
            color=vector(1.0, 0.85, 0.1),
            emissive=True,
        )
        halo = ring(
            pos=pt,
            axis=vector(0, 1, 0),
            radius=0.6,
            thickness=0.05,
            color=color.cyan,
            emissive=True,
        )
        orbs.append({"core": core, "halo": halo, "base_pos": pt, "active": True})

    # 8. Red Lightning Storm Hazard Spheres (Arcade obstacles to dodge)
    hazard_points = [
        vector(-4.0, 3.0, -4.5),
        vector(2.0, 3.2, 1.5),
        vector(-1.0, 2.8, -1.0),
    ]
    hazards = []
    for pt in hazard_points:
        hz = sphere(
            pos=pt,
            radius=0.65,
            color=vector(1.0, 0.15, 0.15),
            emissive=True,
            opacity=0.85,
        )
        spike = cylinder(
            pos=pt - vector(0, 1.1, 0),
            axis=vector(0, 2.2, 0),
            radius=0.08,
            color=color.yellow,
            emissive=True,
        )
        hazards.append({"core": hz, "spike": spike, "base_pos": pt})

    # 9. Docking Recharger Station at Substation (Glowing cyan cylinder pad)
    dock_pad = ring(
        pos=vector(0, 0.1, 4),
        axis=vector(0, 1, 0),
        radius=2.2,
        thickness=0.14,
        color=color.cyan,
        emissive=True,
    )

    return {
        "sun": sun,
        "sun_light": sun_light,
        "solar_panels": solar_panels,
        "turbines": turbines,
        "meters": meters,
        "pulses": pulses,
        "drone_rig": drone_rig,
        "orbs": orbs,
        "hazards": hazards,
        "dock_pad": dock_pad,
    }
