from __future__ import annotations

import random
import tkinter as tk
from tkinter import messagebox


class GameOfLife:
    def __init__(
        self,
        root: tk.Tk,
        rows: int = 100,
        cols: int = 100,
        cell_size: int = 12,
        history_limit: int = 20,
    ):
        self.root = root
        self.root.title("Game of Life — Tkinter")

        self.rows = rows
        self.cols = cols
        self.cell_size = cell_size
        self.history_limit = history_limit

        self.running = False
        self.game_over = False
        self.delay_ms = 120
        self.generation = 0
        self.after_id = None
        self.history = []

        self.grid = [[0 for _ in range(self.cols)] for _ in range(self.rows)]

        self._build_ui()
        self.randomize()

    def _build_ui(self) -> None:
        controls = tk.Frame(self.root, padx=8, pady=6)
        controls.pack(side=tk.TOP, fill=tk.X)

        self.btn_start = tk.Button(
            controls, text="Старт", width=10, command=self.toggle_running
        )
        self.btn_start.pack(side=tk.LEFT, padx=(0, 6))

        self.btn_step = tk.Button(
            controls, text="Крок", width=8, command=self.step_once
        )
        self.btn_step.pack(side=tk.LEFT, padx=(0, 6))

        self.btn_random = tk.Button(
            controls, text="Випадково", width=10, command=self.randomize
        )
        self.btn_random.pack(side=tk.LEFT, padx=(0, 6))

        self.btn_clear = tk.Button(
            controls, text="Очистити", width=10, command=self.clear
        )
        self.btn_clear.pack(side=tk.LEFT, padx=(0, 14))

        tk.Label(controls, text="Швидкість:").pack(side=tk.LEFT)
        self.speed_scale = tk.Scale(
            controls,
            from_=1,
            to=60,
            orient=tk.HORIZONTAL,
            length=150,
            command=self.on_speed_change,
        )
        self.speed_scale.set(8)
        self.speed_scale.pack(side=tk.LEFT, padx=(4, 14))

        self.lbl_gen = tk.Label(
            controls, text="Покоління: 0", font=("Arial", 10, "bold")
        )
        self.lbl_gen.pack(side=tk.RIGHT)

        self.lbl_status = tk.Label(
            self.root,
            text="Готово до запуску",
            anchor="w",
            padx=8,
            pady=3,
            fg="#cccccc",
            bg="#1c1c1c",
            font=("Arial", 9),
        )
        self.lbl_status.pack(side=tk.TOP, fill=tk.X)

        canvas_width = self.cols * self.cell_size
        canvas_height = self.rows * self.cell_size
        self.canvas = tk.Canvas(
            self.root,
            width=canvas_width,
            height=canvas_height,
            bg="#121212",
            highlightthickness=0,
        )
        self.canvas.pack(side=tk.BOTTOM)

        self.canvas.bind("<Button-1>", lambda e: self._paint_cell(e, 1))
        self.canvas.bind("<B1-Motion>", lambda e: self._paint_cell(e, 1))
        self.canvas.bind("<Button-3>", lambda e: self._paint_cell(e, 0))
        self.canvas.bind("<B3-Motion>", lambda e: self._paint_cell(e, 0))

    def _grid_snapshot(self) -> tuple[tuple[int, ...], ...]:
        return tuple(tuple(row) for row in self.grid)

    def _alive_count(self) -> int:
        return sum(sum(row) for row in self.grid)

    def _set_status(self, text: str, color: str = "#cccccc") -> None:
        self.lbl_status.config(text=text, fg=color)

    def _stop_simulation(self) -> None:
        self.running = False
        self.btn_start.config(text="Старт")
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None

    def _reset_cycle_tracking(self) -> None:
        self.game_over = False
        self.history = [self._grid_snapshot()]

    def on_speed_change(self, val: str) -> None:
        fps = max(1, int(val))
        self.delay_ms = int(1000 / fps)

    def _paint_cell(self, event: tk.Event, state: int) -> None:
        col = event.x // self.cell_size
        row = event.y // self.cell_size
        if 0 <= row < self.rows and 0 <= col < self.cols:
            if self.grid[row][col] != state:
                self.grid[row][col] = state
                self._reset_cycle_tracking()
                self._set_status("Поле змінено вручну", "#80cbc4")
                self.draw()

    def toggle_running(self) -> None:
        if self.game_over:
            messagebox.showinfo(
                "Кінець гри",
                "Усі клітини загинули. Натисніть «Випадково» або намалюйте нові клітини.",
            )
            return

        if self.running:
            self._stop_simulation()
            self._set_status("Пауза", "#ffd54f")
        else:
            if self._alive_count() == 0:
                self._trigger_game_over()
                return
            self.running = True
            self.btn_start.config(text="Пауза")
            self._set_status("Симуляція триває...", "#00e676")
            self._loop()

    def step_once(self) -> None:
        if self.running:
            self._stop_simulation()
        if self.game_over:
            messagebox.showinfo("Кінець гри", "Усі клітини загинули.")
            return
        if self._alive_count() == 0:
            self._trigger_game_over()
            return

        self._advance_generation()
        self.draw()

    def randomize(self) -> None:
        self._stop_simulation()
        self.grid = [
            [1 if random.random() < 0.25 else 0 for _ in range(self.cols)]
            for _ in range(self.rows)
        ]
        self.generation = 0
        self._reset_cycle_tracking()
        self._set_status("Згенеровано випадкове поле", "#cccccc")
        self.draw()

    def clear(self) -> None:
        self._stop_simulation()
        self.grid = [[0 for _ in range(self.cols)] for _ in range(self.rows)]
        self.generation = 0
        self.history = []
        self.game_over = True
        self._set_status("Кінець гри: на полі немає живих клітин", "#ff5252")
        self.draw()

    def _trigger_game_over(self) -> None:
        self._stop_simulation()
        self.game_over = True
        self._set_status(
            f"Кінець гри: усі клітини померли на поколінні {self.generation}",
            "#ff5252",
        )
        messagebox.showinfo(
            "Кінець гри",
            f"Усі клітини померли на поколінні {self.generation}!",
        )

    def _advance_generation(self) -> None:
        new_grid = [[0 for _ in range(self.cols)] for _ in range(self.rows)]

        for r in range(self.rows):
            r_prev = (r - 1) % self.rows
            r_next = (r + 1) % self.rows
            for c in range(self.cols):
                c_prev = (c - 1) % self.cols
                c_next = (c + 1) % self.cols

                neighbors = (
                    self.grid[r_prev][c_prev] + self.grid[r_prev][c] + self.grid[r_prev][c_next]
                    + self.grid[r][c_prev]                        + self.grid[r][c_next]
                    + self.grid[r_next][c_prev] + self.grid[r_next][c] + self.grid[r_next][c_next]
                )

                alive = self.grid[r][c] == 1
                if alive and neighbors in (2, 3):
                    new_grid[r][c] = 1
                elif not alive and neighbors == 3:
                    new_grid[r][c] = 1

        self.grid = new_grid
        self.generation += 1

        if self._alive_count() == 0:
            self._trigger_game_over()
            return

        snapshot = self._grid_snapshot()
        if snapshot in self.history:
            steps_ago = len(self.history) - self.history.index(snapshot)
            self._stop_simulation()
            kind = "стабільний стан" if steps_ago == 1 else f"цикл (період {steps_ago})"
            self._set_status(
                f"Зупинено: виявлено повторення стану — {kind}",
                "#ffab40",
            )
            return

        self.history.append(snapshot)
        if len(self.history) > self.history_limit:
            self.history.pop(0)

    def draw(self) -> None:
        self.canvas.delete("all")
        for r in range(self.rows):
            y1 = r * self.cell_size
            y2 = y1 + self.cell_size
            for c in range(self.cols):
                if self.grid[r][c] == 1:
                    x1 = c * self.cell_size
                    x2 = x1 + self.cell_size
                    self.canvas.create_rectangle(
                        x1, y1, x2, y2, fill="#00e676", outline="#1e1e1e"
                    )
        self.lbl_gen.config(text=f"Покоління: {self.generation}")

    def _loop(self) -> None:
        if not self.running:
            return
        self._advance_generation()
        self.draw()
        if self.running:
            self.after_id = self.root.after(self.delay_ms, self._loop)


if __name__ == "__main__":
    root = tk.Tk()
    root.resizable(False, False)
    app = GameOfLife(root)
    root.mainloop()