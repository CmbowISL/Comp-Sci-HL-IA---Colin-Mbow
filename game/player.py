import pygame
from game_configs import CH_color
from player_configs import PLAYER_SPEED, PLAYER_MAX_HEALTH, GUN_START_RESERVE
from game.character import Character
from game.weapon import Weapon

class Player(Character):
    color = CH_color

    def __init__(self, pos):
        super().__init__(pos, PLAYER_SPEED, PLAYER_MAX_HEALTH, Weapon(GUN_START_RESERVE))
        self.trigger_locked = True

    def lock_trigger(self):
        self.trigger_locked = True

    def update(self, dt, world):
        super().update(dt, world)

        keys = pygame.key.get_pressed()
        direction = pygame.Vector2(keys[pygame.K_d] - keys[pygame.K_a],
                                   keys[pygame.K_s] - keys[pygame.K_w])
        self.move(direction, dt, world.walls)

        self.aim_at(pygame.mouse.get_pos())

        if keys[pygame.K_r]:
            self.reload()

        mouse_down = pygame.mouse.get_pressed()[0]
        if not mouse_down:
            self.trigger_locked = False
        elif not self.trigger_locked:
            if self.weapon.is_empty():
                self.reload()
            else:
                self.shoot(world)
