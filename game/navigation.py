import heapq
import math
import random
import pygame
from game_configs import WIDTH, HEIGHT
from player_configs import NAV_DANGER_COST

NEIGHBOURS = [(1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1),
              (1, 1, math.sqrt(2)), (1, -1, math.sqrt(2)), (-1, 1, math.sqrt(2)), (-1, -1, math.sqrt(2))]

class NavGrid:
    def __init__(self, walls, cell_size, clearance):
        self.cell_size = cell_size
        self.clearance = clearance
        self.columns = math.ceil(WIDTH / cell_size)
        self.rows = math.ceil(HEIGHT / cell_size)
        self.blockers = [wall.rect.inflate(clearance * 2, clearance * 2) for wall in walls]

        self.blocked = set()
        for column in range(self.columns):
            for row in range(self.rows):
                if not self.free_point(self.cell_to_pos((column, row))):
                    self.blocked.add((column, row))

    def free_point(self, pos):
        x, y = pos
        if x < self.clearance or y < self.clearance or x > WIDTH - self.clearance or y > HEIGHT - self.clearance:
            return False
        for rect in self.blockers:
            if rect.collidepoint(x, y):
                return False
        return True

    def pos_to_cell(self, pos):
        column = int(pos[0] // self.cell_size)
        row = int(pos[1] // self.cell_size)
        return (max(0, min(self.columns - 1, column)), max(0, min(self.rows - 1, row)))

    def cell_to_pos(self, cell):
        return pygame.Vector2((cell[0] + 0.5) * self.cell_size, (cell[1] + 0.5) * self.cell_size)

    def walkable(self, cell):
        column, row = cell
        return 0 <= column < self.columns and 0 <= row < self.rows and cell not in self.blocked

    def nearest_walkable(self, cell):
        if self.walkable(cell):
            return cell
        for distance in range(1, 10):
            for dc in range(-distance, distance + 1):
                for dr in range(-distance, distance + 1):
                    neighbour = (cell[0] + dc, cell[1] + dr)
                    if max(abs(dc), abs(dr)) == distance and self.walkable(neighbour):
                        return neighbour
        return None

    def random_point(self):
        free = [(c, r) for c in range(self.columns) for r in range(self.rows) if (c, r) not in self.blocked]
        return self.cell_to_pos(random.choice(free))

    def clear_path(self, a, b):
        for rect in self.blockers:
            if rect.clipline(a, b):
                return False
        return True

    def guess(self, a, b):
        return math.hypot(a[0] - b[0], a[1] - b[1])

    def find_path(self, start_pos, goal_pos, danger=None):
        start = self.nearest_walkable(self.pos_to_cell(start_pos))
        goal = self.nearest_walkable(self.pos_to_cell(goal_pos))
        if start is None or goal is None:
            return []

        open_list = [(0, 0, start)]
        came_from = {start: None}
        cost = {start: 0}
        counter = 0
        dangerous = {}

        while open_list:
            _, _, current = heapq.heappop(open_list)
            if current == goal:
                break
            for dc, dr, step in NEIGHBOURS:
                neighbour = (current[0] + dc, current[1] + dr)
                if not self.walkable(neighbour):
                    continue
                if dc != 0 and dr != 0 and not (self.walkable((current[0] + dc, current[1])) and self.walkable((current[0], current[1] + dr))):
                    continue
                new_cost = cost[current] + step
                if danger is not None:
                    if neighbour not in dangerous:
                        dangerous[neighbour] = danger(self.cell_to_pos(neighbour))
                    if dangerous[neighbour]:
                        new_cost += NAV_DANGER_COST
                if neighbour not in cost or new_cost < cost[neighbour]:
                    cost[neighbour] = new_cost
                    came_from[neighbour] = current
                    counter += 1
                    heapq.heappush(open_list, (new_cost + self.guess(neighbour, goal), counter, neighbour))
        else:
            return []

        path = []
        cell = goal
        while cell is not None:
            path.append(self.cell_to_pos(cell))
            cell = came_from[cell]
        path.reverse()
        if self.free_point(goal_pos):
            path[-1] = pygame.Vector2(goal_pos)
        if danger is not None:
            return path[1:]
        return self.smooth(start_pos, path)

    def smooth(self, start_pos, path):
        smoothed = []
        current = pygame.Vector2(start_pos)
        i = 0
        while i < len(path):
            furthest = i
            for j in range(len(path) - 1, i, -1):
                if self.clear_path(current, path[j]):
                    furthest = j
                    break
            smoothed.append(path[furthest])
            current = path[furthest]
            i = furthest + 1
        return smoothed
