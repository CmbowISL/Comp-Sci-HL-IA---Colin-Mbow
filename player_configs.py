# Settings for the player and the NPC
# Sizes and speeds are fractions of the window width, like the map, so they fit any window size

CHARACTER_RADIUS = 0.01 # 15 pixels on a 1512 wide window
PLAYER_SPEED = 0.2 # Window widths per second, 300 pixels per second on a 1512 wide window
PLAYER_MAX_HEALTH = 100

# Gun
GUN_MAG_SIZE = 12 # Bullets in one magazine
GUN_START_RESERVE = 36 # Spare bullets to reload with
GUN_FIRE_COOLDOWN = 0.25 # Seconds between shots
GUN_RELOAD_TIME = 1.5 # Seconds
GUN_SPREAD = 1.5 # Degrees a bullet can randomly go off target, so it isn't perfectly accurate

# Bullets
BULLET_SPEED = 0.6 # Window widths per second, 900 pixels per second on a 1512 wide window
BULLET_RADIUS = 0.0026 # 4 pixels on a 1512 wide window
BULLET_LIFETIME = 2 # Seconds before a bullet disappears
BULLET_DAMAGE = 10 # Health taken away by one bullet

# NPC
NPC_SPEED = 0.16 # Window widths per second, a bit slower than the player
NPC_MAX_HEALTH = 100
NPC_REACTION_TIME = 0.3 # Seconds it has to see the player before it starts shooting
NPC_AIM_ERROR = 4 # Extra degrees its shots can go off target, on top of the gun's spread
NPC_MEMORY_TIME = 6 # Seconds it remembers where it last saw the player
NPC_REPLAN_TIME = 0.5 # Seconds between the NPC thinking again, even if nothing changed
NPC_LOW_HEALTH = 40 # At or below this the NPC wants to heal

# Pathfinding
NAV_CELL_SIZE = 0.016 # Size of one pathfinding square, 24 pixels on a 1512 wide window
NAV_DANGER_COST = 4 # Extra cost for walking through a square the player can see, so the NPC sneaks when it needs to

# Pickups
PICKUP_RADIUS = 0.008 # 12 pixels on a 1512 wide window
PICKUP_RESPAWN_TIME = 15 # Seconds before a picked up item comes back
HEAL_AMOUNT = 40 # Health given by a health pack
AMMO_PICKUP_AMOUNT = 24 # Spare bullets given by an ammo box
