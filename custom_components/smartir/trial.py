"""Signals to try a code before adding the device."""

CLIMATE_MODE = "cool"
# About 24 °C, in the unit of the device file.
TRIAL_TEMPERATURE = {"C": 24, "F": 75, "K": 297}


def off_commands(data: dict) -> list:
    """Return the codes that turn the device off."""
    commands = data["commands"]
    return _present(commands.get(f"off_{CLIMATE_MODE}") or commands.get("off"))


def on_commands(device_type: str, data: dict) -> tuple[list, str]:
    """Return the codes that turn the device on, and the settings they carry."""
    commands = data["commands"]
    power = _present(commands.get("on"))
    if device_type == "climate":
        code, settings = _climate(data)
        return [*power, *_present(code)], settings
    if device_type == "fan":
        for direction in ("default", "forward", "reverse"):
            if isinstance(speeds := commands.get(direction), dict) and speeds:
                speed = next(iter(speeds))
                return [*power, *_present(speeds[speed])], str(speed)
    if not power and device_type == "light":
        return _present(commands.get("brighten")), "brighten"
    return power, "on"


def _present(code) -> list:
    """Return the code in a list, or nothing when it is empty."""
    if isinstance(code, list):
        code = [part for part in code if part]
    return [code] if code else []


def _climate(data: dict) -> tuple[str | None, str]:
    """Follow a mode of an air conditioner down to one of its codes."""
    mode = CLIMATE_MODE
    if mode not in data["commands"]:
        mode = data["operationModes"][0]
    node = data["commands"].get(mode)
    settings = [mode]
    for group in ("presetModes", "fanModes", "swingModes"):
        if not (names := data.get(group)):
            continue
        if not isinstance(node, dict):
            return None, ""
        name = next((name for name in ("-", *names) if name in node), None)
        if name is None:
            return None, ""
        node = node[name]
        if name != "-":
            settings.append(name)
    if isinstance(node, dict):
        unit = data["temperatureUnit"]
        if "-" in node:
            node = node["-"]
        elif node:
            wanted = TRIAL_TEMPERATURE[unit]
            nearest = min(node, key=lambda degrees: abs(float(degrees) - wanted))
            node = node[nearest]
            settings.append(f"{nearest} {'K' if unit == 'K' else f'°{unit}'}")
        else:
            node = None
    return node, " · ".join(settings)
