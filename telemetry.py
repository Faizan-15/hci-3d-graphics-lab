from vpython import wtext


def create_telemetry_hud(scene):
    """Create the real-time wtext telemetry HUD."""
    hud = wtext(text="Initializing SmartGrid 3D Telemetry...")
    scene.append_to_caption("\n")
    return hud


def update_telemetry_hud(hud, state, balance, is_day):
    """Update the dual-coded accessibility HUD with current microgrid metrics."""
    any_fault = any(state["faults"].values())
    if any_fault:
        status_html = (
            "<span style='color:#ff4d4d;font-weight:bold;'>"
            "[FAULT DETECTED — BATTERY BACKUP ACTIVE]"
            "</span>"
        )
    else:
        status_html = (
            "<span style='color:#22c55e;font-weight:bold;'>"
            "[NORMAL OPERATION]"
            "</span>"
        )

    day_str = "DAYLIGHT" if is_day else "NIGHT"
    hud.text = (
        f"<b>Grid Status:</b> {status_html} &nbsp;|&nbsp; "
        f"<b>Time:</b> {state['time_of_day']:04.1f}h ({day_str}) &nbsp;|&nbsp; "
        f"<b>Wind:</b> {state['wind_speed']:.1f} m/s<br>"
        f"<b>Solar:</b> {balance['solar_kw']:.1f} kW &nbsp;|&nbsp; "
        f"<b>Wind Gen:</b> {balance['wind_kw']:.1f} kW &nbsp;|&nbsp; "
        f"<b>Total Supply:</b> {balance['total_supply']:.1f} kW &nbsp;|&nbsp; "
        f"<b>City Load:</b> {balance['city_load']:.1f} kW &nbsp;|&nbsp; "
        f"<b>Battery SoC:</b> {balance['battery_soc']:.1f}%"
    )
