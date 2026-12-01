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

settings = user_settings.load()
audio = Audio(settings)

state = MAIN_MENU
world = None
fog = None
settings_return = None
running = True
dt = 0

while running:
    command = None

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif state == PLAYING:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                command = "pause"
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_F1:
                command = "toggle_debug"
        elif state in (PAUSED, SETTINGS) and event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            command = "resume" if state == PAUSED else "back"
        else:
            clicked = menu.handle_event(event)
            if clicked is not None:
                command = clicked

    if command == "start":
        world = World(levels.LEVEL_1)
        fog = FogOfWar(world)
        state = PLAYING
    elif command == "pause":
        menu = menus.pause_menu(fonts)
        state = PAUSED
    elif command == "resume":
        world.player.lock_trigger()
        state = PLAYING
    elif command == "settings":
        settings_return = (state, menu)
        menu = menus.settings_menu(fonts, settings, overlay=world is not None)
        state = SETTINGS
    elif command in ("toggle_fog", "toggle_debug"):
        key = "fog_of_war" if command == "toggle_fog" else "debug_view"
        user_settings.save(settings)
        settings[key] = not settings[key]
        if state == SETTINGS:
            menu = menus.settings_menu(fonts, settings, overlay=world is not None)
    elif command == "setting_changed":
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

    if state == PLAYING:
        world.update(dt)
        fog.update(world)
        for sound in world.events:
            audio.play(sound)
        world.events.clear()
        if world.is_over():
            menu = menus.game_over_menu(fonts, world.player_won())
            state = GAME_OVER

    pygame.mouse.set_visible(state != PLAYING)

    if world is not None:
        seen_by_player = fog if settings["fog_of_war"] else None
        renderer.draw_world(screen, world, seen_by_player)
        hud.draw_hud(screen, world, fonts, seen_by_player, settings["debug_view"])
    if state == PLAYING:
        hud.draw_crosshair(screen)
    else:
        menu.draw(screen)

    pygame.display.flip()
    dt = min(clock.tick(game_configs.FPS) / 1000, 0.05)

pygame.quit()
