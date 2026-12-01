"""
Maps for the game, new maps can be added here without changing any other code
Everything is written as a fraction of the window (0.5 = halfway across) instead of in pixels,
this way the map stretches to fit whatever size the window is
Walls are (x, y, width, height), pickups are (kind, (x, y))
"""

LEVEL_1 = {
    "name": "Arena",
    "player_spawn": (0.1, 0.5), # Where the player starts
    "npc_spawns": [(0.9, 0.5)], # Where the NPC starts
    "walls": [
        (0.467, 0.384, 0.066, 0.232), # Middle pillar
        (0.265, 0.174, 0.119, 0.046), # Top left
        (0.265, 0.780, 0.119, 0.046), # Bottom left
        (0.616, 0.174, 0.119, 0.046), # Top right
        (0.616, 0.780, 0.119, 0.046), # Bottom right
        (0.198, 0.418, 0.026, 0.163), # Left cover
        (0.776, 0.418, 0.026, 0.163), # Right cover
    ],
    "pickups": [
        ("health", (0.5, 0.105)), # Above the middle pillar
        ("health", (0.5, 0.895)), # Below the middle pillar
        ("ammo", (0.324, 0.5)), # Between the left cover and the pillar
        ("ammo", (0.676, 0.5)), # Between the pillar and the right cover
    ],
}
