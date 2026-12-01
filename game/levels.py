"""
Maps for the game, new maps can be added here without changing any other code
Everything is written as a fraction of the window (0.5 = halfway across) instead of in pixels,
this way the map stretches to fit whatever size the window is
Walls are (x, y, width, height), pickups are (kind, (x, y))
"""

LEVEL_1 = {
    "name": "Arena",
    "player_spawn": (0.1, 0.5),
    "npc_spawns": [(0.9, 0.5)],
    "walls": [
        (0.467, 0.384, 0.066, 0.232),
        (0.265, 0.174, 0.119, 0.046),
        (0.265, 0.780, 0.119, 0.046),
        (0.616, 0.174, 0.119, 0.046),
        (0.616, 0.780, 0.119, 0.046),
        (0.198, 0.418, 0.026, 0.163),
        (0.776, 0.418, 0.026, 0.163),
    ],
    "pickups": [
        ("health", (0.5, 0.105)),
        ("health", (0.5, 0.895)),
        ("ammo", (0.324, 0.5)),
        ("ammo", (0.676, 0.5)),
    ],
}
