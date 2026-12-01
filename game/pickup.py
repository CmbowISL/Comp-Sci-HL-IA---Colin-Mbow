# Health packs and ammo boxes lying on the map, they come back a while after being picked up
import pygame
from game_configs import WIDTH
from player_configs import PICKUP_RADIUS, PICKUP_RESPAWN_TIME, HEAL_AMOUNT, AMMO_PICKUP_AMOUNT

class Pickup:
    def __init__(self, kind, pos):
        self.kind = kind # "health" or "ammo"
        self.pos = pygame.Vector2(pos)
        self.radius = PICKUP_RADIUS * WIDTH
        self.active = True # False while it's waiting to come back
        self.respawn_timer = 0

    def useful_for(self, character): # Only picked up if it would actually help
        if self.kind == "health":
            return character.health < character.max_health
        return True # Spare ammo is always useful

    def give_to(self, character):
        if self.kind == "health":
            character.heal(HEAL_AMOUNT)
        else:
            character.weapon.reserve_ammo += AMMO_PICKUP_AMOUNT
        self.active = False
        self.respawn_timer = PICKUP_RESPAWN_TIME

    def update(self, dt):
        if not self.active:
            self.respawn_timer -= dt
            if self.respawn_timer <= 0:
                self.active = True
