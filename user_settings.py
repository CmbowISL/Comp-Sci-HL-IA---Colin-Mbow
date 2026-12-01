# Settings the player changes in the settings menu, saved to settings.json so they're kept between runs
# (game_configs.py and player_configs.py are different: those are fixed values the player never changes)
import json
import os

FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "settings.json") # Next to main.py
DEFAULTS = {
    "master_volume": 0.8, # 0 = silent, 1 = full volume
    "sfx_volume": 0.8,
    "fog_of_war": True, # False = the player sees the whole map and the NPC
    "debug_view": False, # True = shows what the NPC is thinking (F1 in game)
}

def load():
    settings = dict(DEFAULTS)
    try:
        with open(FILE) as file:
            saved = json.load(file)
        for key in DEFAULTS: # Only takes settings it knows about, so an old or edited file can't break the game
            if key in saved:
                settings[key] = saved[key]
    except (OSError, ValueError): # First run, or the file is broken, so the defaults are used
        pass
    return settings

def save(settings):
    try:
        with open(FILE, "w") as file:
            json.dump(settings, file, indent=2)
    except OSError:
        print("Couldn't save the settings")
