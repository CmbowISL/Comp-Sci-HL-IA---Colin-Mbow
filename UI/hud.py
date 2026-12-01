# Everything drawn on top of the game: health, ammo, the crosshair, and the debug view (F1)
import pygame
from game_configs import WIDTH, HEIGHT, WHITE, BLACK, DARK_GREY, HEALTH_color, NPC_color, HIT_color

PANEL_color = (30, 30, 30) # Dark box behind text, so it can be read on the white floor and in the fog

def draw_hud(screen, world, fonts, fog, debug_view): # fog=None means the player sees everything
    player = world.player
    draw_player_panel(screen, fonts, player)

    for npc in world.npcs: # Small health bar over the NPC, only while the player can see it
        if npc.alive() and (fog is None or world.has_line_of_sight(player.pos, npc.pos)):
            draw_health_bar(screen, npc, npc.pos.x - npc.radius * 1.5, npc.pos.y - npc.radius * 2, npc.radius * 3, 5)

    if debug_view:
        for npc in world.npcs:
            if npc.alive():
                draw_debug(screen, fonts, npc)

def draw_health_bar(screen, character, x, y, width, height):
    pygame.draw.rect(screen, DARK_GREY, (x, y, width, height))
    filled = width * character.health / character.max_health # Fraction of health left
    pygame.draw.rect(screen, HEALTH_color, (x, y, filled, height))

def draw_panel(screen, lines, font, x, y, from_right=False): # A dark box with lines of text in it
    rendered = [font.render(line, True, WHITE) for line in lines]
    width = max(text.get_width() for text in rendered) + 24
    height = len(rendered) * font.get_linesize() + 16
    if from_right: # x is where the right edge goes
        x = x - width
    pygame.draw.rect(screen, PANEL_color, (x, y, width, height), border_radius=8)
    for i, text in enumerate(rendered):
        screen.blit(text, (x + 12, y + 8 + i * font.get_linesize()))
    return pygame.Rect(x, y, width, height)

def draw_player_panel(screen, fonts, player):
    weapon = player.weapon
    ammo = "Reloading..." if weapon.is_reloading() else f"Ammo {weapon.ammo_in_mag} / {weapon.reserve_ammo}"
    panel = draw_panel(screen, [f"Health {player.health} / {player.max_health}", ammo], fonts["normal"], 16, 16)
    draw_health_bar(screen, player, panel.x, panel.bottom + 6, max(panel.width, WIDTH * 0.12), 10)

def draw_crosshair(screen): # Drawn where the mouse is, white under black so it shows on any background
    x, y = pygame.mouse.get_pos()
    for color, width in ((WHITE, 5), (BLACK, 2)):
        pygame.draw.circle(screen, color, (x, y), 9, width)
        pygame.draw.line(screen, color, (x - 14, y), (x + 14, y), width)
        pygame.draw.line(screen, color, (x, y - 14), (x, y + 14), width)

def draw_debug(screen, fonts, npc): # Shows what the NPC knows and plans, even through the fog
    brain = npc.brain
    perception = npc.perception

    # Where it's walking, where it thinks the player is, and where it really is
    points = [npc.pos] + npc.path
    if len(points) >= 2:
        pygame.draw.lines(screen, NPC_color, False, points, 2)
    if perception.last_seen_pos is not None:
        x, y = perception.last_seen_pos
        pygame.draw.line(screen, HIT_color, (x - 10, y - 10), (x + 10, y + 10), 3) # A cross where it last saw the player
        pygame.draw.line(screen, HIT_color, (x - 10, y + 10), (x + 10, y - 10), 3)
    pygame.draw.circle(screen, NPC_color, npc.pos, npc.radius + 4, 2)

    lines = ["NPC debug view (F1 to hide)",
             "Goal: " + (brain.goal.name if brain.goal else "none"),
             "Plan:"]
    if brain.plan:
        for number, action in enumerate(brain.plan, start=1):
            lines.append(f"  {number}. {action.name}" + ("   <- doing" if number == 1 else ""))
    else:
        lines.append("  nothing it can do")
    lines.append(f"Health {npc.health}   Ammo {npc.weapon.ammo_in_mag} / {npc.weapon.reserve_ammo}")
    lines.append("Sees player: " + ("yes" if perception.can_see_target else "no"))
    if perception.last_seen_pos is not None:
        lines.append(f"Last saw player {perception.time_since_seen:.1f} s ago")
    draw_panel(screen, lines, fonts["small"], WIDTH - 16, 16, from_right=True)
