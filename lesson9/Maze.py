from __future__ import annotations

from collections import deque
import random
import time
import tkinter as tk


DIFFICULTIES = {
    "Легкий": (42, 11, 32),
    "Середній": (27, 21, 30),
    "Складний": (41, 31, 28),
}
DIRS = ((0, -1), (0, 1), (-1, 0), (1, 0))


class MazeGame:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Лабіринт — Туман війни та петлі")

        self.difficulty_var = tk.StringVar(value="Середній")
        self.cols, self.rows, self.cell_size = DIFFICULTIES[self.difficulty_var.get()]
        self.start = (1, 1)
        self.goal = (self.cols - 2, self.rows - 2)
        self.grid: list[list[int]] = []
        self.player = self.start
        self.visited: set[tuple[int, int]] = set()
        self.steps = 0
        self.won = False
        self.start_time = 0.0
        self.elapsed = 0
        self.timer_id = None

        self._build_ui()
        self._bind_keys()
        self.new_maze()

    def _build_ui(self) -> None:
        top = tk.Frame(self.root, bg="#1e1e1e", padx=8, pady=6)
        top.pack(side=tk.TOP, fill=tk.X)

        self.lbl_steps = tk.Label(top, text="Кроки: 0", fg="#fff", bg="#1e1e1e", font=("Arial", 10, "bold"))
        self.lbl_steps.pack(side=tk.LEFT)

        self.lbl_time = tk.Label(top, text="Час: 0с", fg="#ffd54f", bg="#1e1e1e", font=("Arial", 10, "bold"))
        self.lbl_time.pack(side=tk.LEFT, padx=(12, 0))

        tk.Label(top, text="Складність:", fg="#ccc", bg="#1e1e1e", font=("Arial", 9)).pack(side=tk.LEFT, padx=(14, 4))
        tk.OptionMenu(top, self.difficulty_var, *DIFFICULTIES, command=lambda _: self.new_maze()).pack(side=tk.LEFT)

        tk.Button(top, text="Новий (N)", width=10, command=self.new_maze).pack(side=tk.RIGHT)

        self.canvas = tk.Canvas(
            self.root,
            width=self.cols * self.cell_size,
            height=self.rows * self.cell_size,
            bg="#121212",
            highlightthickness=0,
        )
        self.canvas.pack(side=tk.BOTTOM)

    def _bind_keys(self) -> None:
        key_moves = {
            "<Up>": (0, -1), "w": (0, -1), "W": (0, -1),
            "<Down>": (0, 1), "s": (0, 1), "S": (0, 1),
            "<Left>": (-1, 0), "a": (-1, 0), "A": (-1, 0),
            "<Right>": (1, 0), "d": (1, 0), "D": (1, 0),
        }
        for key, (dx, dy) in key_moves.items():
            self.root.bind(key, lambda _, x=dx, y=dy: self._move(x, y))

        self.root.bind("n", lambda _: self.new_maze())
        self.root.bind("N", lambda _: self.new_maze())

    def _in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.cols and 0 <= y < self.rows

    def _generate_maze(self) -> list[list[int]]:
        maze = [[1] * self.cols for _ in range(self.rows)]
        stack = [(1, 1)]
        maze[1][1] = 0

        while stack:
            cx, cy = stack[-1]
            options = [
                (cx + dx * 2, cy + dy * 2, cx + dx, cy + dy)
                for dx, dy in DIRS
                if 1 <= cx + dx * 2 < self.cols - 1
                and 1 <= cy + dy * 2 < self.rows - 1
                and maze[cy + dy * 2][cx + dx * 2] == 1
            ]
            if options:
                nx, ny, wx, wy = random.choice(options)
                maze[wy][wx] = maze[ny][nx] = 0
                stack.append((nx, ny))
            else:
                stack.pop()

        # Додаємо петлі, пробиваючи частину тупиків
        for y in range(1, self.rows - 1):
            for x in range(1, self.cols - 1):
                if maze[y][x] != 0:
                    continue
                open_dirs = [(dx, dy) for dx, dy in DIRS if maze[y + dy][x + dx] == 0]
                if len(open_dirs) == 1 and random.random() < 0.55:
                    walls = [
                        (x + dx, y + dy)
                        for dx, dy in DIRS
                        if 1 <= x + dx * 2 < self.cols - 1
                        and 1 <= y + dy * 2 < self.rows - 1
                        and maze[y + dy][x + dx] == 1
                        and maze[y + dy * 2][x + dx * 2] == 0
                    ]
                    if walls:
                        wx, wy = random.choice(walls)
                        maze[wy][wx] = 0

        return maze

    def _has_path(self, maze: list[list[int]]) -> bool:
        if maze[self.start[1]][self.start[0]] != 0 or maze[self.goal[1]][self.goal[0]] != 0:
            return False
        queue = deque([self.start])
        seen = {self.start}
        while queue:
            x, y = queue.popleft()
            if (x, y) == self.goal:
                return True
            for dx, dy in DIRS:
                nx, ny = x + dx, y + dy
                if self._in_bounds(nx, ny) and maze[ny][nx] == 0 and (nx, ny) not in seen:
                    seen.add((nx, ny))
                    queue.append((nx, ny))
        return False

    def _ensure_path(self, maze: list[list[int]]) -> None:
        cx, cy = self.start
        gx, gy = self.goal
        maze[cy][cx] = maze[gy][gx] = 0
        while not self._has_path(maze):
            if cx != gx:
                cx += 1 if gx > cx else -1
            elif cy != gy:
                cy += 1 if gy > cy else -1
            else:
                break
            maze[cy][cx] = 0

    def _pick_endpoints(self, maze: list[list[int]]) -> tuple[tuple[int, int], tuple[int, int]]:
        passages = [
            (x, y)
            for y in range(1, self.rows - 1)
            for x in range(1, self.cols - 1)
            if maze[y][x] == 0
        ]
        if len(passages) < 2:
            return (1, 1), (self.cols - 2, self.rows - 2)

        start = random.choice(passages)
        min_dist = max(4, (self.cols + self.rows) // 3)
        far = [p for p in passages if p != start and abs(p[0] - start[0]) + abs(p[1] - start[1]) >= min_dist]
        goal = random.choice(far or [p for p in passages if p != start])
        return start, goal

    def new_maze(self) -> None:
        if self.timer_id is not None:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None

        cols, rows, self.cell_size = DIFFICULTIES[self.difficulty_var.get()]
        self.cols = cols + (cols % 2 == 0)
        self.rows = rows + (rows % 2 == 0)
        self.canvas.config(width=self.cols * self.cell_size, height=self.rows * self.cell_size)

        self.grid = self._generate_maze()
        self.start, self.goal = self._pick_endpoints(self.grid)
        self._ensure_path(self.grid)

        self.player = self.start
        self.visited = {self.start}
        self.steps = 0
        self.won = False
        self.start_time = time.time()
        self.elapsed = 0

        self._update_hud()
        self._draw()
        self._tick_timer()

    def _move(self, dx: int, dy: int) -> None:
        if self.won:
            return
        nx, ny = self.player[0] + dx, self.player[1] + dy
        if self._in_bounds(nx, ny) and self.grid[ny][nx] == 0:
            self.player = (nx, ny)
            self.visited.add(self.player)
            self.steps += 1
            if self.player == self.goal:
                self.won = True
                if self.timer_id is not None:
                    self.root.after_cancel(self.timer_id)
                    self.timer_id = None
            self._update_hud()
            self._draw()

    def _tick_timer(self) -> None:
        if not self.won:
            self.elapsed = int(time.time() - self.start_time)
            self._update_hud()
            self.timer_id = self.root.after(1000, self._tick_timer)

    def _update_hud(self) -> None:
        self.lbl_steps.config(text=f"Кроки: {self.steps}")
        self.lbl_time.config(text=f"Час: {self.elapsed}с")

    def _is_visible(self, x: int, y: int) -> bool:
        if self.won or (x, y) in self.visited:
            return True
        return abs(self.player[0] - x) <= 2 and abs(self.player[1] - y) <= 2

    def _rect(self, x: int, y: int, fill: str, pad: int = 0) -> None:
        s = self.cell_size
        self.canvas.create_rectangle(x * s + pad, y * s + pad, (x + 1) * s - pad, (y + 1) * s - pad, fill=fill, outline="")

    def _draw(self) -> None:
        self.canvas.delete("all")
        for y in range(self.rows):
            for x in range(self.cols):
                if not self._is_visible(x, y):
                    self._rect(x, y, "#070707")
                elif self.grid[y][x] == 1:
                    self._rect(x, y, "#2b2b2b")
                else:
                    self._rect(x, y, "#1b2838" if (x, y) in self.visited else "#121212")

        if self._is_visible(*self.goal):
            self._rect(*self.goal, "#ff5252", pad=3)
        self._rect(*self.player, "#00e676", pad=3)

        if self.won:
            w, h = self.cols * self.cell_size, self.rows * self.cell_size
            self.canvas.create_rectangle(w // 2 - 185, h // 2 - 45, w // 2 + 185, h // 2 + 45, fill="#1e1e1e", outline="#00e676", width=2)
            self.canvas.create_text(w // 2, h // 2 - 12, text="ЛАБІРИНТ ПРОЙДЕНО!", fill="#00e676", font=("Arial", 15, "bold"))
            self.canvas.create_text(w // 2, h // 2 + 16, text=f"Кроків: {self.steps}  |  Час: {self.elapsed}с  |  N — новий", fill="#fff", font=("Arial", 10))


if __name__ == "__main__":
    root = tk.Tk()
    root.resizable(False, False)
    MazeGame(root)
    root.mainloop()