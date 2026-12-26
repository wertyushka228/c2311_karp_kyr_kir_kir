from __future__ import annotations

import random
import tkinter as tk


class SnakeGame:
    def __init__(
        self,
        root: tk.Tk,
        cols: int = 50,
        rows: int = 100,
        cell_size: int = 24,
        base_delay_ms: int = 120,
        min_delay_ms: int = 65,
    ):
        self.root = root
        self.root.title("Змійка — Tkinter")

        self.cols = cols
        self.rows = rows
        self.cell_size = cell_size
        self.base_delay_ms = base_delay_ms
        self.min_delay_ms = min_delay_ms

        self.best_score = 0
        self.wrap_walls = True  # True — проходження крізь стіни, False — зіткнення завершує гру
        self.after_id = None

        self._build_ui()
        self._bind_events()
        self.reset_game()

    def _build_ui(self) -> None:
        top_bar = tk.Frame(self.root, bg="#1e1e1e", padx=10, pady=8)
        top_bar.pack(side=tk.TOP, fill=tk.X)

        self.lbl_score = tk.Label(
            top_bar,
            text="Рахунок: 0",
            fg="#ffffff",
            bg="#1e1e1e",
            font=("Arial", 12, "bold"),
        )
        self.lbl_score.pack(side=tk.LEFT)

        self.lbl_best = tk.Label(
            top_bar,
            text="Рекорд: 0",
            fg="#ffd54f",
            bg="#1e1e1e",
            font=("Arial", 12, "bold"),
        )
        self.lbl_best.pack(side=tk.LEFT, padx=(18, 0))

        self.btn_restart = tk.Button(
            top_bar,
            text="Нова гра",
            width=10,
            command=self.reset_game,
        )
        self.btn_restart.pack(side=tk.RIGHT)

        self.btn_pause = tk.Button(
            top_bar,
            text="Пауза",
            width=9,
            command=self.toggle_pause,
        )
        self.btn_pause.pack(side=tk.RIGHT, padx=(0, 6))

        self.btn_walls = tk.Button(
            top_bar,
            text="",
            width=16,
            command=self.toggle_wrap_walls,
        )
        self.btn_walls.pack(side=tk.RIGHT, padx=(0, 6))
        self._update_walls_button()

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

    def _bind_events(self) -> None:
        self.root.bind("<Up>", lambda e: self._queue_direction((0, -1)))
        self.root.bind("<Down>", lambda e: self._queue_direction((0, 1)))
        self.root.bind("<Left>", lambda e: self._queue_direction((-1, 0)))
        self.root.bind("<Right>", lambda e: self._queue_direction((1, 0)))

        self.root.bind("w", lambda e: self._queue_direction((0, -1)))
        self.root.bind("W", lambda e: self._queue_direction((0, -1)))
        self.root.bind("s", lambda e: self._queue_direction((0, 1)))
        self.root.bind("S", lambda e: self._queue_direction((0, 1)))
        self.root.bind("a", lambda e: self._queue_direction((-1, 0)))
        self.root.bind("A", lambda e: self._queue_direction((-1, 0)))
        self.root.bind("d", lambda e: self._queue_direction((1, 0)))
        self.root.bind("D", lambda e: self._queue_direction((1, 0)))

        self.root.bind("<space>", lambda e: self.toggle_pause())
        self.root.bind("r", lambda e: self.reset_game())
        self.root.bind("R", lambda e: self.reset_game())

    def _update_walls_button(self) -> None:
        if self.wrap_walls:
            self.btn_walls.config(text="Стіни: Крізь них", fg="#00e676")
        else:
            self.btn_walls.config(text="Стіни: Смерть", fg="#ff5252")

    def toggle_wrap_walls(self) -> None:
        self.wrap_walls = not self.wrap_walls
        self._update_walls_button()
        if not self.game_over:
            self._draw()

    def reset_game(self) -> None:
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None

        start_x = self.cols // 2
        start_y = self.rows // 2
        self.snake = [
            (start_x, start_y),
            (start_x - 1, start_y),
            (start_x - 2, start_y),
        ]
        self.direction = (1, 0)
        self.direction_queue = []
        self.score = 0
        self.paused = False
        self.game_over = False

        self.btn_pause.config(text="Пауза", state=tk.NORMAL)
        self._update_labels()
        self.food = self._spawn_food()
        self._draw()
        self._schedule_next_tick()

    def toggle_pause(self) -> None:
        if self.game_over:
            return
        self.paused = not self.paused
        self.btn_pause.config(text="Продовжити" if self.paused else "Пауза")
        if self.paused:
            if self.after_id is not None:
                self.root.after_cancel(self.after_id)
                self.after_id = None
            self._draw()
        else:
            self._draw()
            self._schedule_next_tick()

    def _queue_direction(self, new_dir: tuple[int, int]) -> None:
        if self.game_over or self.paused:
            return
        last_dir = self.direction_queue[-1] if self.direction_queue else self.direction
        if new_dir[0] == -last_dir[0] and new_dir[1] == -last_dir[1]:
            return
        if new_dir != last_dir and len(self.direction_queue) < 2:
            self.direction_queue.append(new_dir)

    def _spawn_food(self) -> tuple[int, int] | None:
        occupied = set(self.snake)
        free_cells = [
            (x, y)
            for x in range(self.cols)
            for y in range(self.rows)
            if (x, y) not in occupied
        ]
        if not free_cells:
            return None
        return random.choice(free_cells)

    def _current_delay(self) -> int:
        speedup = self.score * 2
        return max(self.min_delay_ms, self.base_delay_ms - speedup)

    def _update_labels(self) -> None:
        if self.score > self.best_score:
            self.best_score = self.score
        self.lbl_score.config(text=f"Рахунок: {self.score}")
        self.lbl_best.config(text=f"Рекорд: {self.best_score}")

    def _step(self) -> None:
        self.after_id = None
        if self.paused or self.game_over:
            return

        if self.direction_queue:
            self.direction = self.direction_queue.pop(0)

        head_x, head_y = self.snake[0]
        dx, dy = self.direction
        next_x = head_x + dx
        next_y = head_y + dy

        if self.wrap_walls:
            next_x %= self.cols
            next_y %= self.rows
        else:
            if not (0 <= next_x < self.cols and 0 <= next_y < self.rows):
                self._finish_game()
                return

        next_head = (next_x, next_y)

        will_eat = self.food is not None and next_head == self.food
        body_to_check = self.snake if will_eat else self.snake[:-1]
        if next_head in body_to_check:
            self._finish_game()
            return

        self.snake.insert(0, next_head)

        if will_eat:
            self.score += 1
            self._update_labels()
            self.food = self._spawn_food()
            if self.food is None:
                self._finish_game(victory=True)
                return
        else:
            self.snake.pop()

        self._draw()
        self._schedule_next_tick()

    def _finish_game(self, victory: bool = False) -> None:
        self.game_over = True
        self.btn_pause.config(state=tk.DISABLED)
        self._draw(victory=victory)

    def _schedule_next_tick(self) -> None:
        if not self.paused and not self.game_over:
            self.after_id = self.root.after(self._current_delay(), self._step)

    def _draw_cell(self, x: int, y: int, fill: str, outline: str = "#121212") -> None:
        x1 = x * self.cell_size
        y1 = y * self.cell_size
        x2 = x1 + self.cell_size
        y2 = y1 + self.cell_size
        self.canvas.create_rectangle(x1, y1, x2, y2, fill=fill, outline=outline)

    def _draw(self, victory: bool = False) -> None:
        self.canvas.delete("all")

        width = self.cols * self.cell_size
        height = self.rows * self.cell_size

        for x in range(1, self.cols):
            px = x * self.cell_size
            self.canvas.create_line(px, 0, px, height, fill="#1a1a1a")
        for y in range(1, self.rows):
            py = y * self.cell_size
            self.canvas.create_line(0, py, width, py, fill="#1a1a1a")

        if self.wrap_walls:
            self.canvas.create_rectangle(
                1, 1, width - 1, height - 1, outline="#00e676", dash=(6, 4)
            )
        else:
            self.canvas.create_rectangle(
                1, 1, width - 1, height - 1, outline="#ff5252", width=2
            )

        if self.food is not None:
            fx, fy = self.food
            pad = max(2, self.cell_size // 6)
            self.canvas.create_oval(
                fx * self.cell_size + pad,
                fy * self.cell_size + pad,
                (fx + 1) * self.cell_size - pad,
                (fy + 1) * self.cell_size - pad,
                fill="#ff5252",
                outline="",
            )

        for idx, (x, y) in enumerate(self.snake):
            color = "#69f0ae" if idx == 0 else "#00c853"
            self._draw_cell(x, y, fill=color)

        if self.paused:
            self.canvas.create_text(
                width // 2,
                height // 2,
                text="ПАУЗА\nНатисніть Space, щоб продовжити",
                fill="#ffd54f",
                font=("Arial", 16, "bold"),
                justify=tk.CENTER,
            )
        elif self.game_over:
            title = "ПЕРЕМОГА!" if victory else "ГРА ЗАКІНЧЕНА"
            self.canvas.create_text(
                width // 2,
                height // 2 - 14,
                text=title,
                fill="#ff5252" if not victory else "#69f0ae",
                font=("Arial", 20, "bold"),
            )
            self.canvas.create_text(
                width // 2,
                height // 2 + 18,
                text=f"Ваш рахунок: {self.score}  |  Натисніть R або «Нова гра»",
                fill="#ffffff",
                font=("Arial", 12),
            )


if __name__ == "__main__":
    root = tk.Tk()
    root.resizable(False, False)
    app = SnakeGame(root)
    root.mainloop()