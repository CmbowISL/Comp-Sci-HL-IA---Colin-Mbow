import random
import pygame
from game_configs import NPC_color
from player_configs import NPC_SPEED, NPC_MAX_HEALTH, GUN_START_RESERVE, NPC_AIM_ERROR
from game.character import Character
from game.weapon import Weapon
from game.perception import Perception
from ai.brain import Brain

class NPC(Character):
    color = NPC_color

    def __init__(self, pos):
        super().__init__(pos, NPC_SPEED, NPC_MAX_HEALTH, Weapon(GUN_START_RESERVE))
        self.perception = Perception()
        self.brain = Brain(self)
        self.path = []
        self.path_goal = None
        self.repath_timer = 0

    def update(self, dt, world):
        super().update(dt, world)
        self.perception.update(self, world.player, world, dt)
        self.repath_timer -= dt
        self.brain.update(world, dt)

    def move_to(self, target, dt, world, avoid=None):
        target = pygame.Vector2(target)
        close_enough = world.nav_grid.cell_size / 2
        if self.pos.distance_to(target) <= close_enough:
            self.stop()
            return True

        if self.path_goal is None or self.path_goal.distance_to(target) > world.nav_grid.cell_size or self.repath_timer <= 0:
            danger = None
            if avoid is not None:
                danger = lambda spot: world.has_line_of_sight(avoid, spot)
            self.path = world.nav_grid.find_path(self.pos, target, danger)
            self.path_goal = target
            self.repath_timer = 1

        if self.path and self.pos.distance_to(self.path[0]) <= close_enough:
            self.path.pop(0)
        next_point = self.path[0] if self.path else target
        direction = next_point - self.pos
        self.move(direction, dt, world.walls)
        if direction.length_squared() > 0:
            self.aim_direction = direction.normalize()
        return False

    def stop(self):
        self.path = []
        self.path_goal = None

    def fire_at(self, target, world):
        self.aim_at(target)
        if self.weapon.can_fire():
            self.aim_direction = self.aim_direction.rotate(random.uniform(-NPC_AIM_ERROR, NPC_AIM_ERROR))
            self.shoot(world)
