# A bullet, flies in a straight line until it hits a wall or a character, leaves the window or runs out of time
import pygame
from game_configs import WIDTH, HEIGHT
from player_configs import BULLET_RADIUS, BULLET_LIFETIME, BULLET_DAMAGE

class Bullet:
    def __init__(self, owner, pos, velocity):
        self.owner = owner # Who shot it, so it can't hit whoever shot it
        self.pos = pygame.Vector2(pos)
        self.velocity = pygame.Vector2(velocity)
        self.radius = BULLET_RADIUS * WIDTH # Fraction turned into pixels for this window size
        self.lifetime = BULLET_LIFETIME
        self.color = owner.color # Same color as whoever shot it
        self.alive = True

    def update(self, dt, world):
        previous = self.pos.copy()
        self.pos += self.velocity * dt
        self.lifetime -= dt

        on_screen = 0 <= self.pos.x <= WIDTH and 0 <= self.pos.y <= HEIGHT
        if self.lifetime <= 0 or not on_screen:
            self.alive = False
            return

        # Checks the whole line it travelled this frame and not just where it ended up,
        # otherwise a fast bullet could skip over a thin wall between two frames
        if not world.has_line_of_sight(previous, self.pos):
            self.alive = False
            return

        for character in world.characters():
            if character is self.owner or not character.alive(): # Can't hit whoever shot it, or someone already dead
                continue
            if character.pos.distance_to(self.pos) <= character.radius + self.radius: # Touching
                character.take_damage(BULLET_DAMAGE)
                world.events.append("hit")
                self.alive = False
                return
