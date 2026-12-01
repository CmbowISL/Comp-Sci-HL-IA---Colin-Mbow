import json
import os

FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "settings.json")
DEFAULTS = {
    "master_volume": 0.8,
    "sfx_volume": 0.8,
    "fog_of_war": True,
    "debug_view": False,
}

def load():
    settings = dict(DEFAULTS)
    try:
        with open(FILE) as file:
            saved = json.load(file)
        for key in DEFAULTS:
            if key in saved:
                settings[key] = saved[key]
    except (OSError, ValueError):
        pass
    return settings

def save(settings):
    try:
        with open(FILE, "w") as file:
            json.dump(settings, file, indent=2)
    except OSError:
        print("Couldn't save the settings")
