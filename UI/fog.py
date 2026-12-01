# Fog of war, the player only sees what's in a straight line from them
# The whole map is always shown, anything out of sight is dark, and what's happening there (the NPC, bullets) is hidden
#
# How it works: what can be seen only changes at the corners of walls, so a ray is fired at every corner
# (and a tiny bit either side of it, to see past the corner). Each ray stops at the first wall it hits,
# and those points, sorted by angle, are the corners of the shape of everything the player can see
import math
import pygame
from game_configs import WIDTH, HEIGHT, FOG_ALPHA

OUT_OF_SIGHT = (0, 0, 0, FOG_ALPHA) # Dark
IN_SIGHT = (0, 0, 0, 0) # Clear
CORNER_NUDGE = 0.0002 # Radians either side of a corner, to see past it

class FogOfWar:
    def __init__(self, world):
        # Every corner and edge of every wall and of the window, edges as (start x, start y, change in x, change in y)
        self.corners = []
        self.edges = []
        for rect in [wall.rect for wall in world.walls] + [pygame.Rect(0, 0, WIDTH, HEIGHT)]:
            points = [rect.topleft, rect.topright, rect.bottomright, rect.bottomleft]
            self.corners += points
            for i in range(4):
                (ax, ay), (bx, by) = points[i], points[(i + 1) % 4]
                self.edges.append((ax, ay, bx - ax, by - ay))

        self.surface = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA) # Drawn over the game, each pixel's alpha says how dark it is
        self.surface.fill(OUT_OF_SIGHT)
        self.visible = [] # Shape of what the player can see right now
        self.last_pos = None

    def update(self, world):
        pos = world.player.pos
        if self.last_pos is not None and pos.distance_to(self.last_pos) < 1: # Hasn't moved, so what it sees hasn't changed
            return
        self.last_pos = pos.copy()

        self.visible = self.visible_shape(pos)
        self.surface.fill(OUT_OF_SIGHT) # Everything goes dark again
        pygame.draw.polygon(self.surface, IN_SIGHT, self.visible) # Then what it can see now gets cleared

    def draw(self, screen):
        screen.blit(self.surface, (0, 0))

    def visible_shape(self, origin):
        angles = []
        for cx, cy in self.corners:
            angle = math.atan2(cy - origin.y, cx - origin.x)
            angles += [angle - CORNER_NUDGE, angle, angle + CORNER_NUDGE]
        angles.sort() # Going round in a circle, so the points make a proper shape
        return [self.cast_ray(origin, angle) for angle in angles]

    def cast_ray(self, origin, angle): # Where a ray from origin at this angle first hits a wall
        dx, dy = math.cos(angle), math.sin(angle)
        nearest = max(WIDTH, HEIGHT) * 2 # Further than anything, the window edge is always closer
        for ax, ay, ex, ey in self.edges:
            # Solving origin + t * (dx, dy) = (ax, ay) + u * (ex, ey), t = how far along the ray, u = how far along the edge
            denominator = dx * ey - dy * ex
            if abs(denominator) < 1e-9: # Parallel, so they never meet
                continue
            px, py = ax - origin.x, ay - origin.y
            t = (px * ey - py * ex) / denominator
            u = (px * dy - py * dx) / denominator
            if t > 0 and 0 <= u <= 1 and t < nearest: # In front of the player, on the edge, and the closest so far
                nearest = t
        return (origin.x + dx * nearest, origin.y + dy * nearest)
