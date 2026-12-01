# The player, WASD to move, mouse to aim, left click to shoot, R to reload
import pygame
from game_configs import CH_color
from player_configs import PLAYER_SPEED, PLAYER_MAX_HEALTH, GUN_START_RESERVE
from game.character import Character
from game.weapon import Weapon

class Player(Character):
    color = CH_color

    def __init__(self, pos):
        super().__init__(pos, PLAYER_SPEED, PLAYER_MAX_HEALTH, Weapon(GUN_START_RESERVE))
        self.trigger_locked = True # Ignores the mouse until it's let go once, so clicking "Start game" doesn't shoot

    def lock_trigger(self): # Used when the game is resumed so clicking "Resume" doesn't shoot
        self.trigger_locked = True

    def update(self, dt, world):
        super().update(dt, world)

        keys = pygame.key.get_pressed() # Keys being held down
        direction = pygame.Vector2(keys[pygame.K_d] - keys[pygame.K_a], # 1 = right, -1 = left, 0 = neither or both
                                   keys[pygame.K_s] - keys[pygame.K_w]) # 1 = down, -1 = up
        self.move(direction, dt, world.walls)

        self.aim_at(pygame.mouse.get_pos()) # Always facing the mouse

        if keys[pygame.K_r]:
            self.reload()

        mouse_down = pygame.mouse.get_pressed()[0] # Left click being held down
        if not mouse_down:
            self.trigger_locked = False
        elif not self.trigger_locked:
            if self.weapon.is_empty():
                self.reload() # Clicking with an empty gun reloads it
            else:
                self.shoot(world) # Holding the button keeps shooting
