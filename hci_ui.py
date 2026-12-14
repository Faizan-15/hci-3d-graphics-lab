from vpython import button, color, slider, vector, wtext


CAMERA_PRESETS = {
    "City Overview": (vector(0, 18, 28), vector(0, -16, -28)),
    "Solar Array Close-Up": (vector(-10, 6, 14), vector(0, -4, -10)),
    "Turbine Ridge View": (vector(-18, 9, -2), vector(8, -3, -4)),
    "Top Grid Map": (vector(0, 36, 0.1), vector(0, -36, 0)),
}


def build_ui(scene, env, state):
    """Create VPython sliders, camera preset buttons, Reset, and 3D click fault handler."""
    scene.append_to_caption("\n<b>Camera Presets:</b>  ")

    def set_camera(preset_name):
        pos, axis = CAMERA_PRESETS[preset_name]
        scene.camera.pos = pos
        scene.camera.axis = axis

    for name in CAMERA_PRESETS:
        button(text=name, bind=lambda _, n=name: set_camera(n))
        scene.append_to_caption("  ")

    def reset_all(_):
        state["time_of_day"] = 12.0
        state["wind_speed"] = 10.0
        state["city_load"] = 70.0
        state["battery_soc"] = 75.0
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
    scene.append_to_caption("\n\n")

    # Sliders
    sliders = {}
    scene.append_to_caption("<b>Time of Day (0-24h):</b> ")
    sliders["time"] = slider(
        min=0, max=24, value=state["time_of_day"], step=0.1, length=240,
        bind=lambda s: state.__setitem__("time_of_day", s.value),
    )
    scene.append_to_caption("   <b>Wind Speed (m/s):</b> ")
    sliders["wind"] = slider(
        min=0, max=25, value=state["wind_speed"], step=0.5, length=220,
        bind=lambda s: state.__setitem__("wind_speed", s.value),
    )
    scene.append_to_caption("   <b>City Load (kW):</b> ")
    sliders["load"] = slider(
        min=20, max=150, value=state["city_load"], step=1, length=220,
        bind=lambda s: state.__setitem__("city_load", s.value),
    )
    scene.append_to_caption("\n<i>Tip: Click any power transmission line or substation in 3D to inject/clear a grid fault.</i>\n\n")

    # Direct 3D click fault injection
    def on_click(_):
        picked = scene.mouse.pick
        if picked is None:
            return
        lines = env["lines"]
        if picked == lines["solar"]:
            state["faults"]["solar"] = not state["faults"]["solar"]
            lines["solar"].color = color.red if state["faults"]["solar"] else color.cyan
        elif picked == lines["wind"]:
            state["faults"]["wind"] = not state["faults"]["wind"]
            lines["wind"].color = color.red if state["faults"]["wind"] else color.cyan
        elif picked in (lines["city"], env["substation"], env["substation_led"]):
            state["faults"]["city"] = not state["faults"]["city"]
            lines["city"].color = color.red if state["faults"]["city"] else color.green

        any_fault = any(state["faults"].values())
        env["substation_led"].color = color.red if any_fault else color.green

    scene.bind("click", on_click)
    return sliders
