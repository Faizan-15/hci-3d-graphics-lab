from vpython import wtext


def create_telemetry_hud(scene):
    """Create the dark-mode styled wtext telemetry HUD."""
    hud = wtext(text="Initializing SmartGrid 3D Telemetry...")
    scene.append_to_caption("\n")
    return hud


def update_telemetry_hud(hud, state, balance, is_day):
    """Update the dual-coded accessibility HUD with arcade score, drone status, and grid metrics."""
    any_fault = any(state["faults"].values())
    if state["game_over"]:
        if state["stability"] <= 0 or state["drone_hp"] <= 0:
            status_badge = (
                "<span style='background:#7f1d1d;color:#fecaca;padding:3px 8px;"
                "border-radius:4px;font-weight:bold;'>"
                f"[BLACKOUT / DRONE DOWN — GAME OVER | FINAL SCORE: {int(state['score'])}]"
                "</span>"
            )
        else:
            status_badge = (
                "<span style='background:#1e3a8a;color:#bfdbfe;padding:3px 8px;"
                "border-radius:4px;font-weight:bold;'>"
                f"[SHIFT COMPLETE — GRID MASTER! | SCORE: {int(state['score'])}]"
                "</span>"
            )
    elif any_fault:
        status_badge = (
            "<span style='background:#7f1d1d;color:#fecaca;padding:3px 8px;"
            "border-radius:4px;font-weight:bold;'>"
            "[FAULT DETECTED — FLY TO RED LINE + SPACE OR CLICK TO REPAIR]"
            "</span>"
        )
    else:
        status_badge = (
            "<span style='background:#14532d;color:#bbf7d0;padding:3px 8px;"
            "border-radius:4px;font-weight:bold;'>"
            "[NORMAL OPERATION]"
            "</span>"
        )

    game_bar = (
        f"<span style='color:#38bdf8;font-weight:bold;'>Score: {int(state['score'])}</span>"
        " &nbsp;|&nbsp; "
        f"<span style='color:#facc15;font-weight:bold;'>Orbs: {state['coins_collected']}</span>"
        " &nbsp;|&nbsp; "
        f"<span style='color:#4ade80;font-weight:bold;'>Drone HP: {state['drone_hp']:.0f}%</span>"
        " &nbsp;|&nbsp; "
        f"<span style='color:#22d3ee;font-weight:bold;'>Turbo Energy: {state['drone_energy']:.0f}%</span>"
        " &nbsp;|&nbsp; "
        f"<span style='color:#f472b6;font-weight:bold;'>Grid Stability: {state['stability']:.0f}%</span>"
        " &nbsp;|&nbsp; "
        f"<span style='color:#fde047;font-weight:bold;'>Time: {state['time_left']:.1f}s</span>"
        "<br>"
    )

    day_str = "DAYLIGHT" if is_day else "NIGHT"
    hud.text = (
        "<div style='padding:10px 14px;background:#0f172a;border:1px solid #1e293b;"
        "border-radius:8px;margin-top:8px;line-height:1.8;'>"
        f"{game_bar}"
        f"<b>Grid Status:</b> {status_badge} &nbsp;&nbsp;|&nbsp;&nbsp; "
        f"<b>Time:</b> {state['time_of_day']:04.1f}h ({day_str}) &nbsp;&nbsp;|&nbsp;&nbsp; "
        f"<b>Wind:</b> {state['wind_speed']:.1f} m/s<br>"
        f"<span style='color:#facc15;'><b>Solar:</b> {balance['solar_kw']:.1f} kW</span>"
        " &nbsp;|&nbsp; "
        f"<span style='color:#38bdf8;'><b>Wind Gen:</b> {balance['wind_kw']:.1f} kW</span>"
        " &nbsp;|&nbsp; "
        f"<span style='color:#e2e8f0;'><b>Total Supply:</b> {balance['total_supply']:.1f} kW</span>"
        " &nbsp;|&nbsp; "
        f"<span style='color:#fb923c;'><b>City Load:</b> {balance['city_load']:.1f} kW</span>"
        " &nbsp;|&nbsp; "
        f"<span style='color:#4ade80;'><b>Battery SoC:</b> {balance['battery_soc']:.1f}%</span>"
        "</div>"
    )
