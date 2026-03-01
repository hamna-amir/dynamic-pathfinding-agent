import pygame
import random
import math
import time
from queue import PriorityQueue

pygame.init()
nodes_visited_display = 0
path_cost_display = 0
execution_time_display = 0
WIDTH = 900
HEIGHT = 700
GRID_SIZE = 30
ROWS = 20
COLS = 20
CELL_SIZE = 25

WHITE = (255,255,255)
BLACK = (0,0,0)
GREEN = (0,255,0)
RED = (255,0,0)
BLUE = (0,0,255)
YELLOW = (255,255,0)
ORANGE = (255,165,0)
PURPLE = (128,0,128)
GRAY = (200,200,200)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Dynamic Pathfinding Agent")

font = pygame.font.SysFont("Arial", 18)

class Node:
    def __init__(self, row, col):
        self.row = row
        self.col = col
        self.x = col * CELL_SIZE
        self.y = row * CELL_SIZE
        self.color = WHITE
        self.neighbors = []
        self.g = float("inf")
        self.h = 0
        self.f = float("inf")
        self.parent = None
        self.is_wall = False

    def draw(self):
        pygame.draw.rect(screen, self.color, (self.x, self.y, CELL_SIZE, CELL_SIZE))
        pygame.draw.rect(screen, GRAY, (self.x, self.y, CELL_SIZE, CELL_SIZE), 1)

    def update_neighbors(self, grid):
        self.neighbors = []
        directions = [(1,0),(-1,0),(0,1),(0,-1)]
        for d in directions:
            r = self.row + d[0]
            c = self.col + d[1]
            if 0 <= r < ROWS and 0 <= c < COLS:
                if not grid[r][c].is_wall:
                    self.neighbors.append(grid[r][c])

def make_grid():
    return [[Node(r,c) for c in range(COLS)] for r in range(ROWS)]

def draw_grid(grid):
    for row in grid:
        for node in row:
            node.draw()

def manhattan(a,b):
    return abs(a.row - b.row) + abs(a.col - b.col)

def euclidean(a,b):
    return math.sqrt((a.row - b.row)**2 + (a.col - b.col)**2)

def reconstruct_path(end):
    path = []
    while end.parent:
        path.append(end)
        end = end.parent
    return path[::-1]

def random_map(grid, density=0.3):
    for row in grid:
        for node in row:
            if random.random() < density:
                node.is_wall = True
                node.color = BLACK

def reset_grid(grid):
    for row in grid:
        for node in row:
            node.color = WHITE
            node.is_wall = False
            node.g = float("inf")
            node.f = float("inf")
            node.parent = None

def search(grid, start, goal, algorithm, heuristic_func, dynamic_mode):
    count = 0
    open_set = PriorityQueue()
    start.g = 0
    start.h = heuristic_func(start, goal)
    start.f = start.h if algorithm == "GBFS" else start.g + start.h
    open_set.put((start.f, count, start))
    visited_nodes = 0

    start_time = time.time()

    current_path = []

    while not open_set.empty():
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()

        current = open_set.get()[2]
        visited_nodes += 1

        if current == goal:
            end_time = time.time()
            return reconstruct_path(goal), visited_nodes, (end_time - start_time)*1000

        for neighbor in current.neighbors:
            temp_g = current.g + 1
            if temp_g < neighbor.g:
                neighbor.parent = current
                neighbor.g = temp_g
                neighbor.h = heuristic_func(neighbor, goal)
                neighbor.f = neighbor.h if algorithm == "GBFS" else neighbor.g + neighbor.h
                count += 1
                open_set.put((neighbor.f, count, neighbor))
                neighbor.color = YELLOW

        if current != start:
            current.color = BLUE

        draw_grid(grid)
        pygame.display.update()

        if dynamic_mode and random.random() < 0.02:
            r = random.randint(0, ROWS-1)
            c = random.randint(0, COLS-1)
            node = grid[r][c]
            if node not in [start, goal] and not node.is_wall:
                node.is_wall = True
                node.color = BLACK
                if node in current_path:
                    return None, visited_nodes, 0

    return None, visited_nodes, 0

def main():
    global nodes_visited_display, path_cost_display, execution_time_display

    grid = make_grid()
    start = None
    goal = None
    running = True
    algorithm = "A*"
    heuristic_func = manhattan
    dynamic_mode = False

    while running:
        screen.fill(WHITE)
        draw_grid(grid)

        # ===== DASHBOARD PANEL =====
        pygame.draw.rect(screen, (230,230,230), (550, 0, 350, 700))

        info1 = font.render(f"Algorithm: {algorithm}", True, BLACK)
        info2 = font.render(f"Heuristic: {'Manhattan' if heuristic_func==manhattan else 'Euclidean'}", True, BLACK)
        info3 = font.render(f"Dynamic Mode: {dynamic_mode}", True, BLACK)

        metric1 = font.render(f"Nodes Visited: {nodes_visited_display}", True, BLACK)
        metric2 = font.render(f"Path Cost: {path_cost_display}", True, BLACK)
        metric3 = font.render(f"Execution Time: {round(execution_time_display,2)} ms", True, BLACK)

        screen.blit(info1, (570, 50))
        screen.blit(info2, (570, 80))
        screen.blit(info3, (570, 110))

        screen.blit(metric1, (570, 180))
        screen.blit(metric2, (570, 210))
        screen.blit(metric3, (570, 240))

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            # ===== MOUSE CONTROLS =====
            if pygame.mouse.get_pressed()[0]:
                pos = pygame.mouse.get_pos()
                row = pos[1] // CELL_SIZE
                col = pos[0] // CELL_SIZE
                if row < ROWS and col < COLS:
                    node = grid[row][col]
                    node.is_wall = True
                    node.color = BLACK

            if pygame.mouse.get_pressed()[2]:
                pos = pygame.mouse.get_pos()
                row = pos[1] // CELL_SIZE
                col = pos[0] // CELL_SIZE
                if row < ROWS and col < COLS:
                    node = grid[row][col]
                    node.is_wall = False
                    node.color = WHITE

            # ===== KEY CONTROLS =====
            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_s:
                    pos = pygame.mouse.get_pos()
                    row = pos[1] // CELL_SIZE
                    col = pos[0] // CELL_SIZE
                    start = grid[row][col]
                    start.color = ORANGE

                if event.key == pygame.K_g:
                    pos = pygame.mouse.get_pos()
                    row = pos[1] // CELL_SIZE
                    col = pos[0] // CELL_SIZE
                    goal = grid[row][col]
                    goal.color = PURPLE

                if event.key == pygame.K_r:
                    random_map(grid)

                if event.key == pygame.K_c:
                    grid = make_grid()
                    start = None
                    goal = None
                    nodes_visited_display = 0
                    path_cost_display = 0
                    execution_time_display = 0

                if event.key == pygame.K_a:
                    algorithm = "A*"

                if event.key == pygame.K_b:
                    algorithm = "GBFS"

                if event.key == pygame.K_h:
                    heuristic_func = euclidean if heuristic_func == manhattan else manhattan

                if event.key == pygame.K_d:
                    dynamic_mode = not dynamic_mode

                # ===== START SEARCH =====
                if event.key == pygame.K_SPACE and start and goal:

                    # Reset metrics before run
                    nodes_visited_display = 0
                    path_cost_display = 0
                    execution_time_display = 0

                    for row in grid:
                        for node in row:
                            node.update_neighbors(grid)
                            node.g = float("inf")
                            node.f = float("inf")
                            node.parent = None
                            if node.color not in (BLACK, ORANGE, PURPLE):
                                node.color = WHITE

                    path, visited, exec_time = search(grid, start, goal, algorithm, heuristic_func, dynamic_mode)

                    if path:
                        nodes_visited_display = visited
                        path_cost_display = len(path)
                        execution_time_display = exec_time

                        for node in path:
                            if node not in (start, goal):
                                node.color = GREEN
                            draw_grid(grid)
                            pygame.display.update()
                            pygame.time.delay(40)

                    else:
                        nodes_visited_display = visited
                        path_cost_display = 0
                        execution_time_display = exec_time

    pygame.quit()
if __name__ == "__main__":
    main()