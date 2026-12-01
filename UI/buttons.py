"""
classes for buttons and sliders
"""
import pygame
from game_configs import WHITE, BLACK, GREY, DARK_GREY

class Button:
    def __init__(self, text, center, command, font, size=(300, 56)):
        self.text = text
        self.command = command
        self.font = font
        width = max(size[0], font.size(text)[0] + 40) # Resizing automatically to the screen size
        self.rect = pygame.Rect(0, 0, width, size[1])
        self.rect.center = center

    def handle_event(self, event):
        if (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 # If the button is clicked do what the button is meant to do
                and self.rect.collidepoint(event.pos)):
            return self.command
        return None

    def draw(self, screen): # Draw it
        hovered = self.rect.collidepoint(pygame.mouse.get_pos())
        pygame.draw.rect(screen, GREY if hovered else WHITE, self.rect, border_radius=8)
        pygame.draw.rect(screen, DARK_GREY, self.rect, width=2, border_radius=8)
        label = self.font.render(self.text, True, BLACK)
        screen.blit(label, label.get_rect(center=self.rect.center))


class Slider: # A bar that can be dragged to change a setting between 0 and 1, e.g. volume
    def __init__(self, label, settings, key, center, font, width=300):
        self.label = label
        self.settings = settings # The dictionary of settings it changes
        self.key = key # Which setting in it
        self.font = font
        self.label_pos = (center[0], center[1] - 14) # Text above the bar
        self.track = pygame.Rect(0, 0, width, 8)
        self.track.center = (center[0], center[1] + 14)
        self.dragging = False

    def handle_event(self, event):
        if (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
                and self.track.inflate(20, 24).collidepoint(event.pos)): # Clicked on or near the bar
            self.dragging = True
            self.set_from_mouse(event.pos[0])
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            self.set_from_mouse(event.pos[0])
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self.dragging:
            self.dragging = False
            return "setting_changed" # Let go, so main.py saves the settings
        return None

    def set_from_mouse(self, x):
        value = (x - self.track.left) / self.track.width # How far along the bar the mouse is
        self.settings[self.key] = round(max(0, min(1, value)), 2) # Kept between 0 and 1

    def draw(self, screen):
        value = self.settings[self.key]
        label = self.font.render(f"{self.label}: {round(value * 100)}%", True, WHITE)
        screen.blit(label, label.get_rect(center=self.label_pos))
        pygame.draw.rect(screen, DARK_GREY, self.track, border_radius=4)
        filled = self.track.copy()
        filled.width = int(self.track.width * value)
        pygame.draw.rect(screen, WHITE, filled, border_radius=4)
        pygame.draw.circle(screen, GREY if self.dragging else WHITE, (filled.right, self.track.centery), 11)
