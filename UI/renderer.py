import pygame
from game_configs import BG_color, WALL_color, HIT_color, DARK_GREY, WHITE, HEALTH_color, AMMO_color

def draw_world(screen, world, fog=None):
    screen.fill(BG_color)

    for pickup in world.pickups:
        if pickup.active:
            draw_pickup(screen, pickup)

    for bullet in world.bullets:
        if can_see(world, fog, bullet.pos):
            pygame.draw.circle(screen, bullet.color, bullet.pos, bullet.radius)

    for character in world.characters():
        if character.alive() and (character is world.player or can_see(world, fog, character.pos)):
            draw_character(screen, character)

    if fog is not None:
        fog.draw(screen)

    for wall in world.walls:
        pygame.draw.rect(screen, WALL_color, wall.rect)

def can_see(world, fog, pos):
    return fog is None or world.has_line_of_sight(world.player.pos, pos)

def draw_character(screen, character):
    barrel_end = character.pos + character.aim_direction * character.radius * 1.8
    pygame.draw.line(screen, DARK_GREY, character.pos, barrel_end, int(character.radius / 3))
    color = HIT_color if character.hit_flash > 0 else character.color
    pygame.draw.circle(screen, color, character.pos, character.radius)

def draw_pickup(screen, pickup):
    x, y = pickup.pos
    r = pickup.radius
    if pickup.kind == "health":
        pygame.draw.circle(screen, HEALTH_color, pickup.pos, r)
        pygame.draw.line(screen, WHITE, (x - r * 0.6, y), (x + r * 0.6, y), 3)
        pygame.draw.line(screen, WHITE, (x, y - r * 0.6), (x, y + r * 0.6), 3)
    else:
        box = pygame.Rect(0, 0, r * 2, r * 2)
        box.center = (x, y)
        pygame.draw.rect(screen, AMMO_color, box, border_radius=3)
        pygame.draw.rect(screen, DARK_GREY, box, 2, border_radius=3)
