from vpython import button, color, slider, vector


CAMERA_PRESETS = {
    "City Overview": (vector(0, 18, 28), vector(0, -16, -28)),
    "Solar Array Close-Up": (vector(-10, 6, 14), vector(0, -4, -10)),
    "Turbine Ridge View": (vector(-18, 9, -2), vector(8, -3, -4)),
    "Top Grid Map": (vector(0, 36, 0.1), vector(0, -36, 0)),
}


def build_ui(scene, env, state):
    """Create dark-mode styled controls, camera presets, auto-cycle, and 3D click handler."""
    scene.append_to_caption(
        """
        <style>
            body { background-color: #0b1120 !important; color: #e2e8f0 !important; font-family: 'Segoe UI', sans-serif; }
            button {
                background: #1e293b; color: #e2e8f0; border: 1px solid #334155;
                border-radius: 6px; padding: 6px 12px; cursor: pointer; font-weight: 600;
            }
            button:hover { background: #334155; border-color: #38bdf8; }
        </style>
        <div style="padding: 10px 14px; background: #111827; border: 1px solid #1e293b; border-radius: 8px; margin-top: 8px;">
        <b>Camera Presets:</b>&nbsp;&nbsp;
        """
    )

    def set_camera(preset_name):
        pos, axis = CAMERA_PRESETS[preset_name]
        scene.camera.pos = pos
        scene.camera.axis = axis

    for name in CAMERA_PRESETS:
        button(text=name, bind=lambda _, n=name: set_camera(n))
        scene.append_to_caption("  ")

    def toggle_auto_cycle(b):
        state["auto_cycle"] = not state["auto_cycle"]
        b.text = "Pause Day Cycle" if state["auto_cycle"] else "Play Day Cycle"

    auto_btn = button(text="Play Day Cycle", bind=toggle_auto_cycle)
    scene.append_to_caption("  ")

    def start_game(_):
        state["game_active"] = True
        state["game_over"] = False
        state["score"] = 0
        state["stability"] = 100.0
        state["time_left"] = 60.0
        state["next_event_in"] = 4.0
        state["auto_cycle"] = True
        auto_btn.text = "Pause Day Cycle"
        state["faults"] = {"solar": False, "wind": False, "city": False}
        env["lines"]["solar"].color = color.cyan
        env["lines"]["wind"].color = color.cyan
        env["lines"]["city"].color = color.green
        env["substation_led"].color = color.green

    button(text="Start 60s Game", bind=start_game)
    scene.append_to_caption("  ")

    def battery_boost(_):
        if state["battery_soc"] >= 15.0:
            state["battery_soc"] -= 15.0
            state["stability"] = min(100.0, state["stability"] + 20.0)

    button(text="Battery Boost (+20% Stab)", bind=battery_boost)
    scene.append_to_caption("  ")

    def reset_all(_):
        state["time_of_day"] = 12.0
        state["wind_speed"] = 10.0
        state["city_load"] = 70.0
        state["battery_soc"] = 75.0
        state["auto_cycle"] = False
        state["game_active"] = False
        state["game_over"] = False
        state["score"] = 0
        state["stability"] = 100.0
        state["time_left"] = 60.0
        auto_btn.text = "Play Day Cycle"
        state["faults"]["solar"] = False
        state["faults"]["wind"] = False
        state["faults"]["city"] = False
        sliders["time"].value = 12.0
        sliders["wind"].value = 10.0
        sliders["load"].value = 70.0
        env["lines"]["solar"].color = color.cyan
        env["lines"]["wind"].color = color.cyan
        env["lines"]["city"].color = color.green
        env["substation_led"].color = color.green
        set_camera("City Overview")

    button(text="Reset All", bind=reset_all)
    scene.append_to_caption("&nbsp;&nbsp;|&nbsp;&nbsp;<b>Scenarios:</b>&nbsp;")

    def apply_scenario(time_v, wind_v, load_v):
        state["time_of_day"] = time_v
        state["wind_speed"] = wind_v
        state["city_load"] = load_v
        sliders["time"].value = time_v
        sliders["wind"].value = wind_v
        sliders["load"].value = load_v

    button(text="Peak Noon", bind=lambda _: apply_scenario(12.0, 12.0, 65.0))
    scene.append_to_caption("  ")
    button(text="Stormy Night", bind=lambda _: apply_scenario(22.0, 22.0, 110.0))
    scene.append_to_caption("  ")
    button(text="High Load", bind=lambda _: apply_scenario(16.5, 6.0, 140.0))
    scene.append_to_caption("<br><br>")

    # Sliders
    sliders = {}
    scene.append_to_caption("<b>Time of Day (0-24h):</b> ")
    sliders["time"] = slider(
        min=0, max=24, value=state["time_of_day"], step=0.1, length=230,
        bind=lambda s: state.__setitem__("time_of_day", s.value),
    )
    scene.append_to_caption("   <b>Wind Speed (m/s):</b> ")
    sliders["wind"] = slider(
        min=0, max=25, value=state["wind_speed"], step=0.5, length=210,
        bind=lambda s: state.__setitem__("wind_speed", s.value),
    )
    scene.append_to_caption("   <b>City Load (kW):</b> ")
    sliders["load"] = slider(
        min=20, max=150, value=state["city_load"], step=1, length=210,
        bind=lambda s: state.__setitem__("city_load", s.value),
    )
    scene.append_to_caption(
        "<br><span style='color:#94a3b8;font-size:12px;'>"
        "Controls: Move 3D Drone with <b>WASD / Arrows</b> + press <b>Space</b> near a red line to repair, or <b>Click</b> any red line in 3D."
        "</span></div>"
    )

    # Direct 3D click fault injection
    def on_click(_):
        picked = scene.mouse.pick
        if picked is None:
            return
        lines = env["lines"]
        if picked == lines["solar"]:
            was_fault = state["faults"]["solar"]
            state["faults"]["solar"] = not was_fault
            lines["solar"].color = color.red if not was_fault else color.cyan
            if state["game_active"] and was_fault:
                state["score"] += 100
        elif picked == lines["wind"]:
            was_fault = state["faults"]["wind"]
            state["faults"]["wind"] = not was_fault
            lines["wind"].color = color.red if not was_fault else color.cyan
            if state["game_active"] and was_fault:
                state["score"] += 100
        elif picked in (lines["city"], env["substation"], env["substation_led"]):
            was_fault = state["faults"]["city"]
            state["faults"]["city"] = not was_fault
            lines["city"].color = color.red if not was_fault else color.green
            if state["game_active"] and was_fault:
                state["score"] += 150

        any_fault = any(state["faults"].values())
        env["substation_led"].color = color.red if any_fault else color.green

    scene.bind("click", on_click)

    # Keyboard controls for 3D Maintenance Drone
    def on_keydown(evt):
        k = evt.key.lower()
        if k in ("w", "up", "s", "down", "a", "left", "d", "right", " "):
            state["keys"].add(k)

    def on_keyup(evt):
        k = evt.key.lower()
        state["keys"].discard(k)

    scene.bind("keydown", on_keydown)
    scene.bind("keyup", on_keyup)
    return sliders
