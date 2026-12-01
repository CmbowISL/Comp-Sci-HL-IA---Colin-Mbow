"""
Menus include: Main menu, settings, pause menu, and game over.
"""

import pygame
from game_configs import HEIGHT, WIDTH, BG_color, TITLE, BLACK, WHITE
from UI.buttons import Button, Slider

BUTTON_SPACING = 75

class Menu:
    def __init__(self, title, fonts, overlay = False, title_y = HEIGHT // 4,
                 first_widget_y = HEIGHT // 2 - 60):
        self.title = title
        self.fonts = fonts
        self.overlay = overlay # Draw the menu over the game and make the game behind a bit darker
        self.title_y = title_y
        self.widgets = []
        self.next_y = first_widget_y
        self._shade = None 

    def add_button(self, text, command):
        self.widgets.append(Button(text, (WIDTH // 2, self.next_y), command,
                                   self.fonts["button"]))
        self.next_y += BUTTON_SPACING

    def add_slider(self, label, settings, key):
        self.widgets.append(Slider(label, settings, key, (WIDTH // 2, self.next_y), self.fonts["normal"]))
        self.next_y += BUTTON_SPACING

    def handle_event(self, event): # For buttons and sliders
        for widget in self.widgets:
            command = widget.handle_event(event)
            if command is not None:
                return command
        return None

    def draw(self, screen):
        if self.overlay:
            if self._shade is None:     # built once, then reused
                self._shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                self._shade.fill((0, 0, 0, 170))
            screen.blit(self._shade, (0, 0))
        else:
            screen.fill(BLACK)

        title = self.fonts["title"].render(self.title, True, WHITE)
        screen.blit(title, title.get_rect(center=(WIDTH // 2, self.title_y)))
        for widget in self.widgets:
            widget.draw(screen)


def main_menu(fonts):
    menu = Menu(TITLE, fonts)
    menu.add_button("Start game", "start")
    menu.add_button("Settings", "settings")
    menu.add_button("Exit game", "quit")
    return menu


def pause_menu(fonts):
    menu = Menu("Paused", fonts, overlay=True)
    menu.add_button("Resume", "resume")
    menu.add_button("Settings", "settings")
    menu.add_button("Exit to main menu", "main_menu")
    menu.add_button("Exit game", "quit")
    return menu


def on_off(value):
    return "On" if value else "Off"


def settings_menu(fonts, settings, overlay=False): # overlay=True when it's opened from the pause menu
    menu = Menu("Settings", fonts, overlay=overlay)
    menu.add_slider("Master volume", settings, "master_volume")
    menu.add_slider("Sound effects volume", settings, "sfx_volume")
    menu.add_button("Fog of war: " + on_off(settings["fog_of_war"]), "toggle_fog")
    menu.add_button("Debug view (F1): " + on_off(settings["debug_view"]), "toggle_debug")
    menu.add_button("Back", "back")
    return menu


def game_over_menu(fonts, player_won):
    title = "You win!" if player_won else "You lose"
    menu = Menu(title, fonts, overlay=True)
    menu.add_button("Play again", "start") # Same command as "Start game", a new match
    menu.add_button("Main menu", "main_menu")
    menu.add_button("Exit game", "quit")
    return menu
