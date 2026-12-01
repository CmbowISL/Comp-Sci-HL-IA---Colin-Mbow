# Main.py

import pygame
import game_configs
import user_settings
from UI import menus
from UI import renderer
from UI import hud
from UI.fog import FogOfWar
from UI.audio import Audio
from game import levels
from game.world import World


# Initial stuff:
pygame.init()

fonts = {
    "title": pygame.font.Font(None, 90),
    "button": pygame.font.Font(None, 36),
    "normal": pygame.font.Font(None, 30),
    "small": pygame.font.Font(None, 22),
}

MAIN_MENU = "main_menu"
PLAYING = "playing"
PAUSED = "paused"
SETTINGS = "settings"
GAME_OVER = "game_over"
menu = menus.main_menu(fonts)


screen = pygame.display.set_mode((game_configs.WIDTH, game_configs.HEIGHT))
pygame.display.set_caption(game_configs.TITLE)
clock = pygame.time.Clock()

settings = user_settings.load() # Volume, fog of war and debug view, kept between runs
audio = Audio(settings)

# Starting game
state = MAIN_MENU
world = None # World is created when the match starts
fog = None # What the player can see right now, also made when the match starts
settings_return = None # The state and menu to go back to when the settings menu closes
running = True
dt = 0

# Game loop
while running:
    command = None # What was clicked/pressed this frame

    # Events have to be read every frame or the window won't show/respond
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif state == PLAYING:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE: # Esc pauses the game
                command = "pause"
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_F1: # F1 shows or hides the debug view
                command = "toggle_debug"
        elif state in (PAUSED, SETTINGS) and event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            command = "resume" if state == PAUSED else "back" # Esc also closes the menu it opened
        else:
            clicked = menu.handle_event(event) # For buttons and sliders
            if clicked is not None:
                command = clicked

    # Change state depending on what was clicked/pressed:
    if command == "start": # "Start game" and "Play again"
        world = World(levels.LEVEL_1) # Builds the map, the player and the NPC
        fog = FogOfWar(world)
        state = PLAYING
    elif command == "pause":
        menu = menus.pause_menu(fonts)
        state = PAUSED
    elif command == "resume":
        world.player.lock_trigger() # So clicking "Resume" doesn't shoot
        state = PLAYING
    elif command == "settings":
        settings_return = (state, menu) # Remembered so "Back" goes to wherever settings was opened from
        menu = menus.settings_menu(fonts, settings, overlay=world is not None)
        state = SETTINGS
    elif command in ("toggle_fog", "toggle_debug"):
        key = "fog_of_war" if command == "toggle_fog" else "debug_view"
        settings[key] = not settings[key]
        user_settings.save(settings)
        if state == SETTINGS: # Rebuilt so the button shows the new setting
            menu = menus.settings_menu(fonts, settings, overlay=world is not None)
    elif command == "setting_changed": # A slider was let go
        user_settings.save(settings)
    elif command == "back":
        state, menu = settings_return
    elif command == "main_menu":
        world = None
        fog = None
        menu = menus.main_menu(fonts)
        state = MAIN_MENU
    elif command == "quit":
        running = False

    # Update:
    if state == PLAYING:
        world.update(dt)
        fog.update(world)
        for sound in world.events: # A sound for everything that happened this frame
            audio.play(sound)
        world.events.clear()
        if world.is_over():
            menu = menus.game_over_menu(fonts, world.player_won())
            state = GAME_OVER

    pygame.mouse.set_visible(state != PLAYING) # The crosshair replaces the mouse pointer while playing

    # Draw:
    if world is not None:
        seen_by_player = fog if settings["fog_of_war"] else None # With fog of war off, the player sees everything
        renderer.draw_world(screen, world, seen_by_player)
        hud.draw_hud(screen, world, fonts, seen_by_player, settings["debug_view"])
    if state == PLAYING:
        hud.draw_crosshair(screen)
    else:
        menu.draw(screen) # Pause, settings and game over menus make the game behind them darker

    pygame.display.flip()
    dt = min(clock.tick(game_configs.FPS) / 1000, 0.05) # Seconds since last frame, capped so a lag spike can't make the player skip through a wall

pygame.quit()
