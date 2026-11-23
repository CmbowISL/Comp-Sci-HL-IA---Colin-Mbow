from game_configs import WIDTH, HEIGHT
from player_configs import NAV_CELL_SIZE
from game.wall import Wall
from game.player import Player
from game.npc import NPC
from game.navigation import NavGrid

class World:
    def __init__(self, level):
        self.walls = []
        for x, y, width, height in level["walls"]: # Turning the fractions into pixels for this window size
            self.walls.append(Wall(x * WIDTH, y * HEIGHT, width * WIDTH, height * HEIGHT))

        x, y = level["player_spawn"]
        self.player = Player((x * WIDTH, y * HEIGHT)) # Spawn points turned into pixels too
        self.npcs = []
        for x, y in level["npc_spawns"]:
            self.npcs.append(NPC((x * WIDTH, y * HEIGHT)))

        self.bullets = [] # Every bullet flying right now

        # Squares the NPC can walk on, worked out once per map, its middle stays a bit more than its radius away from walls
        self.nav_grid = NavGrid(self.walls, NAV_CELL_SIZE * WIDTH, self.player.radius * 1.3)

    def characters(self): # Everyone in the match
        return [self.player] + self.npcs

    def has_line_of_sight(self, start, end): # True if no wall is in the way between two points
        # pygame's clipline can give a different answer for lines that just touch a corner depending on which end it
        # starts from, so the points always go in the same order: if the NPC can see the player, the player can see the NPC
        start, end = sorted([tuple(start), tuple(end)])
        for wall in self.walls:
            if wall.rect.clipline(start, end):
                return False
        return True

    def update(self, dt):
        for character in self.characters():
            if character.alive(): # Dead characters don't do anything
                character.update(dt, self)

        for bullet in self.bullets:
            bullet.update(dt, self)
        self.bullets = [bullet for bullet in self.bullets if bullet.alive] # Removing bullets that hit something

    def is_over(self): # The player died or every NPC did
        if not self.player.alive():
            return True
        for npc in self.npcs:
            if npc.alive():
                return False
        return True
