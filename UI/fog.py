import math
import pygame
from game_configs import WIDTH, HEIGHT, FOG_ALPHA

OUT_OF_SIGHT = (0, 0, 0, FOG_ALPHA)
IN_SIGHT = (0, 0, 0, 0)
CORNER_NUDGE = 0.0002

class FogOfWar:
    def __init__(self, world):
        self.corners = []
        self.edges = []
        for rect in [wall.rect for wall in world.walls] + [pygame.Rect(0, 0, WIDTH, HEIGHT)]:
            points = [rect.topleft, rect.topright, rect.bottomright, rect.bottomleft]
            self.corners += points
            for i in range(4):
                (ax, ay), (bx, by) = points[i], points[(i + 1) % 4]
                self.edges.append((ax, ay, bx - ax, by - ay))

        self.surface = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        self.surface.fill(OUT_OF_SIGHT)
        self.visible = []
        self.last_pos = None

    def update(self, world):
        pos = world.player.pos
        if self.last_pos is not None and pos.distance_to(self.last_pos) < 1:
            return
        self.last_pos = pos.copy()

        self.visible = self.visible_shape(pos)
        self.surface.fill(OUT_OF_SIGHT)
        pygame.draw.polygon(self.surface, IN_SIGHT, self.visible)

    def draw(self, screen):
        screen.blit(self.surface, (0, 0))

    def visible_shape(self, origin):
        angles = []
        for cx, cy in self.corners:
            angle = math.atan2(cy - origin.y, cx - origin.x)
            angles += [angle - CORNER_NUDGE, angle, angle + CORNER_NUDGE]
        angles.sort()
        return [self.cast_ray(origin, angle) for angle in angles]

    def cast_ray(self, origin, angle):
        dx, dy = math.cos(angle), math.sin(angle)
        nearest = max(WIDTH, HEIGHT) * 2
        for ax, ay, ex, ey in self.edges:
            denominator = dx * ey - dy * ex
            if abs(denominator) < 1e-9:
                continue
            px, py = ax - origin.x, ay - origin.y
            t = (px * ey - py * ex) / denominator
            u = (px * dy - py * dx) / denominator
            if t > 0 and 0 <= u <= 1 and t < nearest:
                nearest = t
        return (origin.x + dx * nearest, origin.y + dy * nearest)
