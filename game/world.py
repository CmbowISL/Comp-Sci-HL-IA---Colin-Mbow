from game_configs import WIDTH, HEIGHT
from player_configs import NAV_CELL_SIZE
from game.wall import Wall
from game.player import Player
from game.npc import NPC
from game.pickup import Pickup
from game.navigation import NavGrid

class World:
    def __init__(self, level):
        self.walls = []
        for x, y, width, height in level["walls"]:
            self.walls.append(Wall(x * WIDTH, y * HEIGHT, width * WIDTH, height * HEIGHT))

        x, y = level["player_spawn"]
        self.player = Player((x * WIDTH, y * HEIGHT))
        self.npcs = []
        for x, y in level["npc_spawns"]:
            self.npcs.append(NPC((x * WIDTH, y * HEIGHT)))

        self.pickups = []
        for kind, (x, y) in level["pickups"]:
            self.pickups.append(Pickup(kind, (x * WIDTH, y * HEIGHT)))

        self.bullets = []
        self.events = []

        self.nav_grid = NavGrid(self.walls, NAV_CELL_SIZE * WIDTH, self.player.radius * 1.3)

    def characters(self):
        return [self.player] + self.npcs

    def has_line_of_sight(self, start, end):
        start, end = sorted([tuple(start), tuple(end)])
        for wall in self.walls:
            if wall.rect.clipline(start, end):
                return False
        return True

    def update(self, dt):
        for character in self.characters():
            if character.alive():
                character.update(dt, self)

        for bullet in self.bullets:
            bullet.update(dt, self)
        self.bullets = [bullet for bullet in self.bullets if bullet.alive]

        for pickup in self.pickups:
            pickup.update(dt)
        self.collect_pickups()

    def collect_pickups(self):
        for character in self.characters():
            for pickup in self.pickups:
                touching = character.pos.distance_to(pickup.pos) <= character.radius + pickup.radius
                if character.alive() and pickup.active and touching and pickup.useful_for(character):
                    pickup.give_to(character)
                    self.events.append("pickup")

    def active_pickups(self, kind):
        return [pickup for pickup in self.pickups if pickup.active and pickup.kind == kind]

    def is_over(self):
        if not self.player.alive():
            return True
        for npc in self.npcs:
            if npc.alive():
                return False
        return True

    def player_won(self):
        return self.player.alive()
