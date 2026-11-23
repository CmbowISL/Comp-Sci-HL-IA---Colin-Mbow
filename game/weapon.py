# The gun, the player and the NPC both use the same one
import random
from game_configs import WIDTH
from player_configs import GUN_MAG_SIZE, GUN_FIRE_COOLDOWN, GUN_RELOAD_TIME, GUN_SPREAD, BULLET_SPEED
from game.bullet import Bullet

class Weapon:
    def __init__(self, reserve_ammo):
        self.mag_size = GUN_MAG_SIZE
        self.ammo_in_mag = GUN_MAG_SIZE # Starts with a full magazine
        self.reserve_ammo = reserve_ammo # Spare bullets to reload with
        self.cooldown = 0 # Seconds until it can shoot again
        self.reload_timer = 0 # Seconds until the reload is done, 0 = not reloading

    def is_reloading(self):
        return self.reload_timer > 0

    def is_empty(self):
        return self.ammo_in_mag == 0

    def can_fire(self):
        return not self.is_reloading() and self.cooldown <= 0 and self.ammo_in_mag > 0

    def can_reload(self): # Not already reloading, magazine isn't full and there are spare bullets
        return not self.is_reloading() and self.ammo_in_mag < self.mag_size and self.reserve_ammo > 0

    def start_reload(self):
        if self.can_reload():
            self.reload_timer = GUN_RELOAD_TIME

    def fire(self, owner, direction): # Gives back the new bullet, or None if the gun can't shoot right now
        if not self.can_fire():
            return None
        self.ammo_in_mag -= 1
        self.cooldown = GUN_FIRE_COOLDOWN
        shot_direction = direction.rotate(random.uniform(-GUN_SPREAD, GUN_SPREAD)) # Slightly off target
        start = owner.pos + shot_direction * owner.radius # Starts at the edge of whoever shot it
        return Bullet(owner, start, shot_direction * BULLET_SPEED * WIDTH)

    def update(self, dt):
        self.cooldown = max(0, self.cooldown - dt)
        if self.is_reloading():
            self.reload_timer -= dt
            if self.reload_timer <= 0: # Reload is done
                self.reload_timer = 0
                needed = self.mag_size - self.ammo_in_mag
                taken = min(needed, self.reserve_ammo) # Can't take more spare bullets than are left
                self.ammo_in_mag += taken
                self.reserve_ammo -= taken
