from vpython import box, canvas, color, cylinder, sphere, vector, rate


def create_scene():
    """Configure the dark-mode VPython WebGL canvas."""
    scene = canvas(
        title="SmartGrid 3D — Solar & Wind Microgrid Digital Twin",
        width=1180,
        height=520,
        background=vector(0.03, 0.05, 0.1),
        ambient=color.gray(0.3),
        center=vector(0, 2, 0),
    )
    scene.camera.pos = vector(0, 18, 28)
    scene.camera.axis = vector(0, -16, -28)
    return scene


def build_environment():
    """Create realistic city, roads, substation, and clickable transmission lines."""
    # Ground plane
    ground = box(
        pos=vector(0, -0.15, 0),
        size=vector(44, 0.3, 32),
        color=vector(0.07, 0.09, 0.13),
    )

    # Subtle road & site-grid strips
    box(pos=vector(0, 0.01, 4), size=vector(42, 0.02, 1.4), color=vector(0.12, 0.15, 0.2))
    box(pos=vector(4.5, 0.01, 0), size=vector(1.4, 0.02, 30), color=vector(0.12, 0.15, 0.2))

    # Smart-city buildings with multi-row windows & rooftop beacons
    building_specs = [
        (vector(8, 2.5, -4), vector(2.6, 5.0, 2.6)),
        (vector(12.5, 3.8, -2.5), vector(3.0, 7.6, 3.0)),
        (vector(9, 2.0, 2.5), vector(2.4, 4.0, 2.4)),
        (vector(13.5, 4.2, 3.8), vector(2.8, 8.4, 2.8)),
    ]
    buildings = []
    windows = []
    for pos, size in building_specs:
        b = box(pos=pos, size=size, color=vector(0.13, 0.17, 0.23))
        buildings.append(b)
        # Multi-floor window strips
        floors = max(2, int(size.y // 1.6))
        for f in range(floors):
            y_off = -size.y * 0.32 + f * (size.y * 0.65 / max(1, floors - 1))
            w = box(
                pos=pos + vector(0, y_off, size.z / 2 + 0.02),
                size=vector(size.x * 0.72, 0.38, 0.04),
                color=color.yellow,
                emissive=True,
            )
            windows.append(w)
        # Rooftop antenna mast
        cylinder(
            pos=pos + vector(0, size.y / 2, 0),
            axis=vector(0, 0.9, 0),
            radius=0.05,
            color=color.gray(0.6),
        )

    # Battery substation (center hub: x = 0, z = 4)
    substation = box(
        pos=vector(0, 1.0, 4),
        size=vector(3.4, 2.0, 2.6),
        color=vector(0.16, 0.22, 0.28),
    )
    box(
        pos=vector(0, 0.05, 4),
        size=vector(4.2, 0.1, 3.4),
        color=vector(0.22, 0.26, 0.32),
    )
    substation_led = sphere(
        pos=vector(0, 2.25, 4),
        radius=0.32,
        color=color.green,
        emissive=True,
    )

    # Power transmission lines (clickable for fault injection)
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
        pos=vector(1.7, 1.0, 4),
        axis=vector(6.3, 0, -1.5),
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
