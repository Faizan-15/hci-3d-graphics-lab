from vpython import box, canvas, color, cylinder, sphere, vector, rate


def create_scene():
    """Configure the dark-mode VPython WebGL canvas."""
    scene = canvas(
        title="SmartGrid 3D — Solar & Wind Microgrid Digital Twin",
        width=1100,
        height=620,
        background=color.black,
        ambient=color.gray(0.25),
        center=vector(0, 2, 0),
    )
    scene.camera.pos = vector(0, 18, 28)
    scene.camera.axis = vector(0, -16, -28)
    return scene


def build_environment():
    """Create static city, substation, and power transmission lines."""
    # Ground plane
    ground = box(
        pos=vector(0, -0.15, 0),
        size=vector(40, 0.3, 30),
        color=vector(0.08, 0.1, 0.14),
    )

    # Smart-city buildings (right side: x = 6..14)
    building_specs = [
        (vector(8, 2.5, -4), vector(2.5, 5, 2.5)),
        (vector(12, 3.5, -2), vector(2.8, 7, 2.8)),
        (vector(9, 2.0, 3), vector(2.4, 4, 2.4)),
        (vector(13, 4.0, 4), vector(2.6, 8, 2.6)),
    ]
    buildings = []
    windows = []
    for pos, size in building_specs:
        b = box(pos=pos, size=size, color=vector(0.14, 0.18, 0.24))
        w = box(
            pos=pos + vector(0, 0.4, size.z / 2 + 0.02),
            size=vector(size.x * 0.65, size.y * 0.5, 0.05),
            color=color.yellow,
            emissive=True,
        )
        buildings.append(b)
        windows.append(w)

    # Battery substation (center hub: x = 0, z = 4)
    substation = box(
        pos=vector(0, 1.0, 4),
        size=vector(3.2, 2.0, 2.4),
        color=vector(0.18, 0.24, 0.3),
    )
    substation_led = sphere(
        pos=vector(0, 2.2, 4),
        radius=0.35,
        color=color.green,
        emissive=True,
    )

    # Power transmission lines (clickable for fault injection later)
    line_solar = cylinder(
        pos=vector(-10, 0.25, 4),
        axis=vector(8.5, 0.75, 0),
        radius=0.14,
        color=color.cyan,
        emissive=True,
    )
    line_wind = cylinder(
        pos=vector(-10, 0.25, -6),
        axis=vector(10, 0.75, 10),
        radius=0.14,
        color=color.cyan,
        emissive=True,
    )
    line_city = cylinder(
        pos=vector(1.6, 1.0, 4),
        axis=vector(6.4, 0, -1),
        radius=0.16,
        color=color.green,
        emissive=True,
    )

    return {
        "ground": ground,
        "buildings": buildings,
        "windows": windows,
        "substation": substation,
        "substation_led": substation_led,
        "lines": {
            "solar": line_solar,
            "wind": line_wind,
            "city": line_city,
        },
    }


if __name__ == "__main__":
    create_scene()
    build_environment()
    while True:
        rate(30)
