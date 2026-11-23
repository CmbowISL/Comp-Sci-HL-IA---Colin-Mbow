# Drawing the game: the map, the characters and bullets, then the fog of war over them
import pygame
from game_configs import BG_color, WALL_color, HIT_color, DARK_GREY

def draw_world(screen, world, fog=None): # Draw everything in the match, fog=None means the player sees everything
    screen.fill(BG_color)

    for bullet in world.bullets:
        if can_see(world, fog, bullet.pos):
            pygame.draw.circle(screen, bullet.color, bullet.pos, bullet.radius)

    for character in world.characters():
        if character.alive() and (character is world.player or can_see(world, fog, character.pos)):
            draw_character(screen, character)

    if fog is not None:
        fog.draw(screen)

    # Walls go on top of the fog, so a wall the player has found stays clear even when it's not in sight
    for wall in world.walls:
        if fog is None or wall_seen(fog, wall):
            pygame.draw.rect(screen, WALL_color, wall.rect)

def can_see(world, fog, pos): # Moving things are only drawn while the player can see them right now
    return fog is None or world.has_line_of_sight(world.player.pos, pos)

def wall_seen(fog, wall): # A wall counts as found once any side of it has been seen
    rect = wall.rect.inflate(16, 16) # Checks just outside the wall, because the inside of a wall can never be seen
    for point in [rect.topleft, rect.midtop, rect.topright, rect.midright,
                  rect.bottomright, rect.midbottom, rect.bottomleft, rect.midleft]:
        if fog.explored(point):
            return True
    return False

def draw_character(screen, character):
    barrel_end = character.pos + character.aim_direction * character.radius * 1.8 # Gun sticks out the way it's facing
    pygame.draw.line(screen, DARK_GREY, character.pos, barrel_end, int(character.radius / 3))
    color = HIT_color if character.hit_flash > 0 else character.color # Flashes when it gets hit
    pygame.draw.circle(screen, color, character.pos, character.radius)
