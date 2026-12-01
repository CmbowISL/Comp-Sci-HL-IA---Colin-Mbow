import pygame
from game_configs import WIDTH, HEIGHT
from player_configs import BULLET_RADIUS, BULLET_LIFETIME, BULLET_DAMAGE

class Bullet:
    def __init__(self, owner, pos, velocity):
        self.owner = owner
        self.pos = pygame.Vector2(pos)
        self.velocity = pygame.Vector2(velocity)
        self.radius = BULLET_RADIUS * WIDTH
        self.lifetime = BULLET_LIFETIME
        self.color = owner.color
        self.alive = True

    def update(self, dt, world):
        previous = self.pos.copy()
        self.pos += self.velocity * dt
        self.lifetime -= dt

        on_screen = 0 <= self.pos.x <= WIDTH and 0 <= self.pos.y <= HEIGHT
        if self.lifetime <= 0 or not on_screen:
            self.alive = False
            return

        if not world.has_line_of_sight(previous, self.pos):
            self.alive = False
            return

        for character in world.characters():
            if character is self.owner or not character.alive():
                continue
            if character.pos.distance_to(self.pos) <= character.radius + self.radius:
                character.take_damage(BULLET_DAMAGE)
                world.events.append("hit")
                self.alive = False
                return
