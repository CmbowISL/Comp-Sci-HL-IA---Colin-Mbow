# Things the player and the NPC both have, so it only has to be written once
import pygame
from game_configs import WIDTH, HEIGHT, BLACK
from player_configs import CHARACTER_RADIUS

class Character:
    color = BLACK

    def __init__(self, pos, speed, max_health, weapon):
        self.pos = pygame.Vector2(pos)
        self.radius = CHARACTER_RADIUS * WIDTH # Fractions turned into pixels for this window size
        self.speed = speed * WIDTH
        self.max_health = max_health
        self.health = max_health
        self.weapon = weapon
        self.aim_direction = pygame.Vector2(1, 0) # Which way it's facing, starts facing right
        self.hit_flash = 0 # Seconds left of flashing after getting hit

    def alive(self):
        return self.health > 0

    def take_damage(self, amount):
        self.health = max(0, self.health - amount) # Can't go below 0
        self.hit_flash = 0.1

    def heal(self, amount):
        self.health = min(self.max_health, self.health + amount) # Can't go above max health

    def aim_at(self, target): # Face towards a point
        direction = pygame.Vector2(target) - self.pos
        if direction.length_squared() > 0: # Can't face a point it's standing exactly on
            self.aim_direction = direction.normalize()

    def shoot(self, world): # Shoot where it's facing, does nothing if the gun can't shoot right now
        bullet = self.weapon.fire(self, self.aim_direction)
        if bullet is not None:
            world.bullets.append(bullet)
            world.events.append("shoot") # So the UI can play a sound, the game itself never plays sounds

    def reload(self):
        self.weapon.start_reload()

    def update(self, dt, world):
        self.weapon.update(dt) # Cooldown and reload timers
        self.hit_flash = max(0, self.hit_flash - dt)

    def move(self, direction, dt, walls): # Move in a direction and slide along walls
        if direction.length_squared() == 0: # Not moving
            return
        velocity = direction.normalize() * self.speed * dt # normalize() so going diagonally isn't faster

        # Moving one axis at a time is what lets it slide along a wall instead of getting stuck on it
        self.pos.x += velocity.x
        self.wall_collisions(walls, velocity.x, 0)
        self.pos.y += velocity.y
        self.wall_collisions(walls, 0, velocity.y)

        # Staying inside the window
        self.pos.x = max(self.radius, min(WIDTH - self.radius, self.pos.x))
        self.pos.y = max(self.radius, min(HEIGHT - self.radius, self.pos.y))

    def wall_collisions(self, walls, dx, dy): # Push it back out of any wall it walked into
        r = self.radius
        for wall in walls:
            rect = wall.rect
            # Collides as a square even though it's drawn as a circle, simpler maths and feels the same
            touching = (self.pos.x + r > rect.left and self.pos.x - r < rect.right
                        and self.pos.y + r > rect.top and self.pos.y - r < rect.bottom)
            if not touching:
                continue
            if dx > 0: # Was moving right, so put it back on the left side of the wall
                self.pos.x = rect.left - r
            elif dx < 0:
                self.pos.x = rect.right + r
            if dy > 0: # Was moving down, so put it back on the top side of the wall
                self.pos.y = rect.top - r
            elif dy < 0:
                self.pos.y = rect.bottom + r
