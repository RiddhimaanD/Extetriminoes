"""Tkinter presentation layer for the UI-independent ExTetris engine."""

import sys
import tkinter as tk
from tkinter import ttk

from game_config import GameConfig


class TkGameView:
    """Render engine snapshots and translate keyboard input into engine calls."""

    CELL_SIZE = 28
    BACKGROUND = "#17191d"
    EMPTY_CELL = "#25282e"
    GRID_LINE = "#3b4048"
    ACTIVE_CELL = "#61c7c1"
    SETTLED_CELL = "#6b8fd6"
    TEXT_COLOR = "#f1f3f5"

    ACTION_METHODS = {
        "move_left": "move_left",
        "move_right": "move_right",
        "soft_drop": "soft_drop",
        "hard_drop": "hard_drop",
        "rotate_clockwise": "rotate_clockwise",
        "rotate_counterclockwise": "rotate_counterclockwise",
        "toggle_pause": "toggle_pause",
        "new_game": "new_game",
    }

    TK_KEY_NAMES = {
        "left": "Left",
        "arrowleft": "Left",
        "right": "Right",
        "arrowright": "Right",
        "up": "Up",
        "arrowup": "Up",
        "down": "Down",
        "arrowdown": "Down",
        "space": "space",
        "escape": "Escape",
        "esc": "Escape",
        "enter": "Return",
        "return": "Return",
        "tab": "Tab",
    }

    def __init__(self, root: tk.Tk, config: GameConfig, engine=None):
        self.root = root
        self.config = config
        self.engine = engine if engine is not None else config.create_engine()
        self._after_id = None
        self._cell_size = self.CELL_SIZE

        self.root.title("ExTetris")
        self.root.configure(background=self.BACKGROUND)
        self._build_widgets()
        self._bind_controls()
        self.render()
        self._sync_timer()

    def _build_widgets(self) -> None:
        frame = ttk.Frame(self.root, padding=12)
        frame.pack(fill="both", expand=True)

        self.score_label = ttk.Label(frame, text="Score: 0")
        self.score_label.pack(anchor="w")
        self.lines_label = ttk.Label(frame, text="Lines: 0")
        self.lines_label.pack(anchor="w")
        self.status_label = ttk.Label(frame, text="")
        self.status_label.pack(anchor="w", pady=(0, 8))

        width = self.engine.board.width * self._cell_size
        height = self.engine.board.height * self._cell_size
        self.canvas = tk.Canvas(
            frame,
            width=width,
            height=height,
            background=self.EMPTY_CELL,
            highlightthickness=1,
            highlightbackground=self.GRID_LINE,
        )
        self.canvas.pack()

        controls_text = "   ".join(
            f"{action.replace('_', ' ')}: {key}"
            for action, key in self.config.controls.items()
        )
        self.controls_label = ttk.Label(
            frame, text=controls_text, wraplength=width, justify="left"
        )
        self.controls_label.pack(anchor="w", pady=(8, 0))

    def _bind_controls(self) -> None:
        for action, key_name in self.config.controls.items():
            if action not in self.ACTION_METHODS:
                continue
            key = self._tk_key_name(key_name)
            self.root.bind(
                f"<KeyPress-{key}>",
                lambda event, selected_action=action: self._handle_action(selected_action),
            )

    @classmethod
    def _tk_key_name(cls, key_name: str) -> str:
        normalized = key_name.strip()
        alias = cls.TK_KEY_NAMES.get(normalized.casefold())
        if alias is not None:
            return alias
        if len(normalized) == 1:
            return normalized.casefold()
        return normalized

    def _handle_action(self, action: str):
        method_name = self.ACTION_METHODS[action]
        getattr(self.engine, method_name)()
        self.render()
        # Movement and rotation must not restart the gravity interval: doing
        # so would let repeated key presses postpone gravity indefinitely.
        if action in {"hard_drop", "toggle_pause", "new_game"}:
            self._sync_timer()
        return "break"

    def render(self) -> None:
        """Redraw the board, active piece, score, and status from a snapshot."""
        state = self.engine.snapshot()
        self.canvas.delete("all")

        settled = state["board"]
        for row in range(self.engine.board.height):
            for column in range(self.engine.board.width):
                color = self.SETTLED_CELL if settled[row, column] else self.EMPTY_CELL
                self._draw_cell(row, column, color)

        piece = state["piece"]
        if piece is not None:
            origin_row, origin_column = state["position"]
            for piece_row, row_cells in enumerate(piece):
                for piece_column, occupied in enumerate(row_cells):
                    if occupied:
                        self._draw_cell(
                            origin_row + piece_row,
                            origin_column + piece_column,
                            self.ACTIVE_CELL,
                        )

        self.score_label.configure(text=f"Score: {state['score']}")
        self.lines_label.configure(text=f"Lines: {state['lines_cleared']}")
        if state["game_over"]:
            status = f"Game over — press {self.config.controls['new_game']} to restart"
        elif state["paused"]:
            status = "Paused"
        else:
            status = ""
        self.status_label.configure(text=status)

    def _draw_cell(self, row: int, column: int, color: str) -> None:
        size = self._cell_size
        x0 = column * size
        y0 = row * size
        self.canvas.create_rectangle(
            x0,
            y0,
            x0 + size,
            y0 + size,
            fill=color,
            outline=self.GRID_LINE,
        )

    def _sync_timer(self) -> None:
        if self._after_id is not None:
            self.root.after_cancel(self._after_id)
            self._after_id = None
        if not self.engine.paused and not self.engine.game_over:
            self._after_id = self.root.after(
                self.engine.gravity_interval_ms,
                self._on_gravity_tick,
            )

    def _on_gravity_tick(self) -> None:
        self._after_id = None
        self.engine.tick()
        self.render()
        self._sync_timer()


def main(config_path: str = "game_config.example.json") -> None:
    """Launch the view with a JSON variant (defaults to the example config)."""
    config = GameConfig.from_file(config_path)
    root = tk.Tk()
    TkGameView(root, config)
    root.mainloop()


if __name__ == "__main__":
    selected_path = sys.argv[1] if len(sys.argv) > 1 else "game_config.example.json"
    main(selected_path)
