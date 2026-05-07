import tkinter as tk
from tkinter import messagebox
from queue import Queue, PriorityQueue
import time

ROWS = 20
CELL_SIZE = 30

WINDOW_SIZE = ROWS * CELL_SIZE

# Colors
WHITE = "white"
BLACK = "black"
ORANGE = "orange"
PURPLE = "purple"
GREEN = "green"
RED = "red"
YELLOW = "yellow"
LIGHTBLUE = "lightblue"

# Modes
mode = "obstacle"

root = tk.Tk()
root.title("AI Smart Ambulance Routing System")

canvas = tk.Canvas(
    root,
    width=WINDOW_SIZE,
    height=WINDOW_SIZE,
    bg="white"
)
canvas.grid(row=0, column=0, rowspan=20)

info_frame = tk.Frame(root)
info_frame.grid(row=0, column=1, padx=10)

grid = []
start = None
end = None

bfs_result = None
astar_result = None


class Node:
    def __init__(self, row, col):
        self.row = row
        self.col = col

        self.color = WHITE

        self.weight = 1

        self.rect = canvas.create_rectangle(
            col * CELL_SIZE,
            row * CELL_SIZE,
            (col + 1) * CELL_SIZE,
            (row + 1) * CELL_SIZE,
            fill=WHITE,
            outline="gray"
        )

        self.neighbors = []

    def get_pos(self):
        return self.row, self.col

    def set_color(self, color):
        self.color = color
        canvas.itemconfig(self.rect, fill=color)

    def is_barrier(self):
        return self.color == BLACK

    def update_neighbors(self):
        self.neighbors = []

        directions = [
            (1, 0),
            (-1, 0),
            (0, 1),
            (0, -1)
        ]

        for dr, dc in directions:

            r = self.row + dr
            c = self.col + dc

            if 0 <= r < ROWS and 0 <= c < ROWS:

                neighbor = grid[r][c]

                if not neighbor.is_barrier():
                    self.neighbors.append(neighbor)


# Create Grid
for i in range(ROWS):

    row = []

    for j in range(ROWS):

        node = Node(i, j)

        row.append(node)

    grid.append(row)


# =========================
# HEURISTIC
# =========================
def heuristic(p1, p2):

    x1, y1 = p1
    x2, y2 = p2

    return abs(x1 - x2) + abs(y1 - y2)


# =========================
# RECONSTRUCT PATH
# =========================
def reconstruct_path(came_from, current):

    while current in came_from:

        current = came_from[current]

        if current != start:
            current.set_color(GREEN)

        root.update()


# =========================
# BFS
# =========================
def bfs():

    global bfs_result

    for row in grid:
        for node in row:
            node.update_neighbors()

    start_time = time.time()

    queue = Queue()

    queue.put(start)

    visited = {start}

    came_from = {}

    nodes = 0

    while not queue.empty():

        current = queue.get()

        nodes += 1

        if current == end:

            reconstruct_path(came_from, end)

            bfs_result = (
                time.time() - start_time,
                nodes
            )

            update_stats()

            return

        for neighbor in current.neighbors:

            if neighbor not in visited:

                visited.add(neighbor)

                came_from[neighbor] = current

                queue.put(neighbor)

                if neighbor != end:
                    neighbor.set_color(RED)

        root.update()


# =========================
# A STAR
# =========================
def astar():

    global astar_result

    for row in grid:
        for node in row:
            node.update_neighbors()

    start_time = time.time()

    count = 0

    open_set = PriorityQueue()

    open_set.put((0, count, start))

    came_from = {}

    g_score = {
        node: float("inf")
        for row in grid
        for node in row
    }

    g_score[start] = 0

    f_score = {
        node: float("inf")
        for row in grid
        for node in row
    }

    f_score[start] = heuristic(
        start.get_pos(),
        end.get_pos()
    )

    open_hash = {start}

    nodes = 0

    while not open_set.empty():

        current = open_set.get()[2]

        open_hash.remove(current)

        nodes += 1

        if current == end:

            reconstruct_path(came_from, end)

            astar_result = (
                time.time() - start_time,
                nodes
            )

            update_stats()

            return

        for neighbor in current.neighbors:

            temp_g = g_score[current] + neighbor.weight

            if temp_g < g_score[neighbor]:

                came_from[neighbor] = current

                g_score[neighbor] = temp_g

                f_score[neighbor] = (
                    temp_g +
                    heuristic(
                        neighbor.get_pos(),
                        end.get_pos()
                    )
                )

                if neighbor not in open_hash:

                    count += 1

                    open_set.put(
                        (
                            f_score[neighbor],
                            count,
                            neighbor
                        )
                    )

                    open_hash.add(neighbor)

                    if neighbor != end:
                        neighbor.set_color(LIGHTBLUE)

        root.update()


# =========================
# UPDATE STATS
# =========================
def update_stats():

    if bfs_result:

        bfs_label.config(
            text=f"BFS: {bfs_result[0]:.5f}s | Nodes: {bfs_result[1]}"
        )

    if astar_result:

        astar_label.config(
            text=f"A*: {astar_result[0]:.5f}s | Nodes: {astar_result[1]}"
        )


# =========================
# CLEAR GRID
# =========================
def clear_grid():

    global start, end
    global bfs_result, astar_result

    start = None
    end = None

    bfs_result = None
    astar_result = None

    bfs_label.config(text="BFS: ")
    astar_label.config(text="A*: ")

    for row in grid:
        for node in row:

            node.set_color(WHITE)

            node.weight = 1


# =========================
# CLICK HANDLER
# =========================
def grid_click(event):

    global start, end

    row = event.y // CELL_SIZE
    col = event.x // CELL_SIZE

    node = grid[row][col]

    if mode == "start":

        if start:
            start.set_color(WHITE)

        start = node
        node.set_color(ORANGE)

    elif mode == "end":

        if end:
            end.set_color(WHITE)

        end = node
        node.set_color(PURPLE)

    elif mode == "obstacle":

        if node != start and node != end:
            node.set_color(BLACK)

    elif mode == "traffic":

        if node != start and node != end:
            node.set_color(YELLOW)
            node.weight = 5

    elif mode == "erase":

        node.set_color(WHITE)
        node.weight = 1


canvas.bind("<Button-1>", grid_click)


# =========================
# MODE FUNCTIONS
# =========================
def set_mode(m):
    global mode
    mode = m


# =========================
# BUTTONS
# =========================
tk.Label(
    info_frame,
    text="AI Ambulance Routing",
    font=("Arial", 16, "bold")
).pack(pady=10)

tk.Button(
    info_frame,
    text="Set Ambulance",
    width=20,
    command=lambda: set_mode("start")
).pack(pady=5)

tk.Button(
    info_frame,
    text="Set Hospital",
    width=20,
    command=lambda: set_mode("end")
).pack(pady=5)

tk.Button(
    info_frame,
    text="Add Obstacle",
    width=20,
    command=lambda: set_mode("obstacle")
).pack(pady=5)

tk.Button(
    info_frame,
    text="Add Traffic",
    width=20,
    command=lambda: set_mode("traffic")
).pack(pady=5)

tk.Button(
    info_frame,
    text="Erase",
    width=20,
    command=lambda: set_mode("erase")
).pack(pady=5)

tk.Button(
    info_frame,
    text="Run BFS",
    width=20,
    bg="lightgreen",
    command=bfs
).pack(pady=10)

tk.Button(
    info_frame,
    text="Run A*",
    width=20,
    bg="lightblue",
    command=astar
).pack(pady=5)

tk.Button(
    info_frame,
    text="Clear Grid",
    width=20,
    bg="tomato",
    command=clear_grid
).pack(pady=10)

# Stats
bfs_label = tk.Label(info_frame, text="BFS: ")
bfs_label.pack(pady=5)

astar_label = tk.Label(info_frame, text="A*: ")
astar_label.pack(pady=5)

# Legend
tk.Label(
    info_frame,
    text="\nLegend:",
    font=("Arial", 12, "bold")
).pack()

legend = [
    "Orange = Ambulance",
    "Purple = Hospital",
    "Black = Obstacle",
    "Yellow = Traffic",
    "Green = Final Path"
]

for item in legend:
    tk.Label(info_frame, text=item).pack()

root.mainloop()