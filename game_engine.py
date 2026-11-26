"""UI-independent rules and state for an ExTetris game.

The view owns drawing, keyboard bindings, and timing. It calls ``tick`` on its
preferred schedule and redraws from ``snapshot`` after each state change.
"""

from typing import Callable, Optional, Sequence, Tuple

from allextetrominoes import get_any_extetromino
from game_board import Board
from game_shape import LegacyMatrixShape, Shape
from game_piece_selection import PieceSelectionStrategy
from game_shape_catalog import ShapeCatalog


PieceFactory = Callable[[], object]
Position = Tuple[int, int]


class GameEngine:
    """Run a Tetris-style game without depending on a particular UI toolkit.

    Args:
        board: The board state to use. A default 10 by 20 board is created when
            omitted.
        piece_factory: Compatibility factory returning a ``Shape`` or a
            matrix. Use ``catalog`` and ``selection_strategy`` for the new API.
        extetromino_distribution: Piece indices passed to the default factory.
            Repeated indices increase their selection probability.
        catalog: Named shapes available to the selection strategy.
        selection_strategy: Policy that chooses a shape from ``catalog``.
        spawn_position: Optional ``(row, column)`` origin for each new piece.
            If omitted, pieces spawn at row zero and are horizontally centered.
        gravity_interval_ms: Timer interval for the view's gravity schedule.
        line_clear_points: Points awarded per cleared row.

    The view drives time by calling ``tick``; this class creates no windows,
    timers, or event bindings.
    """

    def __init__(
        self,
        board: Optional[Board] = None,
        piece_factory: Optional[PieceFactory] = None,
        extetromino_distribution: Sequence[int] = range(1, 8),
        *,
        catalog: Optional[ShapeCatalog] = None,
        selection_strategy: Optional[PieceSelectionStrategy] = None,
        spawn_position: Optional[Position] = None,
        gravity_interval_ms: int = 500,
        line_clear_points: int = 100,
    ):
        self.board = board if board is not None else Board(width=10, height=20)
        if (catalog is None) != (selection_strategy is None):
            raise ValueError("catalog and selection_strategy must be provided together")
        if piece_factory is not None and catalog is not None:
            raise ValueError("Use either piece_factory or catalog/selection_strategy")
        if spawn_position is not None:
            self._validate_position(spawn_position)
        self.spawn_position = spawn_position
        self.set_gravity_interval(gravity_interval_ms)
        if isinstance(line_clear_points, bool) or not isinstance(line_clear_points, int):
            raise TypeError("line_clear_points must be an integer")
        if line_clear_points < 0:
            raise ValueError("line_clear_points cannot be negative")
        self.line_clear_points = line_clear_points

        self.catalog = catalog
        self.selection_strategy = selection_strategy
        self.extetromino_distribution = tuple(extetromino_distribution)
        if (
            self.catalog is None
            and not self.extetromino_distribution
            and piece_factory is None
        ):
            raise ValueError("The piece distribution must contain at least one index")
        self.piece_factory = piece_factory or (
            lambda: get_any_extetromino(self.extetromino_distribution)
        )

        self.current_piece: Optional[Shape] = None
        self.piece_position = (0, 0)  # (row, column) of the piece matrix origin
        self.lines_cleared = 0
        self.score = 0
        self.paused = False
        self.game_over = False
        self.new_game()

    def new_game(self) -> None:
        """Reset the board and spawn a fresh piece."""
        self.board.reset()
        self.lines_cleared = 0
        self.score = 0
        self.paused = False
        self.game_over = False
        self._spawn_piece()

    def toggle_pause(self) -> bool:
        """Toggle pause and return the new pause state."""
        if not self.game_over:
            self.paused = not self.paused
        return self.paused

    def move(self, row_delta: int, column_delta: int) -> bool:
        """Move the active piece if the destination is legal.

        Returns ``True`` when the piece moved, otherwise ``False``. Generic
        movement never locks a piece; call ``move_down`` or ``tick`` for a
        gravity step that should lock on landing.
        """
        if any(
            isinstance(value, bool) or not isinstance(value, int)
            for value in (row_delta, column_delta)
        ):
            raise TypeError("Movement deltas must be integers")
        if row_delta == 0 and column_delta == 0:
            return False
        if self.paused or self.game_over or self.current_piece is None:
            return False
        row, column = self.piece_position
        destination = (row + row_delta, column + column_delta)
        if not self._can_place(self.current_piece.matrix, destination):
            return False
        self.piece_position = destination
        return True

    def move_left(self) -> bool:
        return self.move(0, -1)

    def move_right(self) -> bool:
        return self.move(0, 1)

    def move_down(self) -> bool:
        """Soft-drop one row, locking and spawning when the piece has landed."""
        if self.paused or self.game_over or self.current_piece is None:
            return False
        if self.move(1, 0):
            return True
        self._lock_current_piece()
        return False

    def soft_drop(self) -> bool:
        """Perform one player-requested downward step.

        Soft drops use the same movement and locking rules as gravity ticks and
        do not add drop-distance points in this scoring model.
        """
        return self.move_down()

    def tick(self) -> bool:
        """Advance one gravity step; the view calls this on its timer."""
        return self.move_down()

    def set_gravity_interval(self, milliseconds: int) -> int:
        """Set the view's gravity timer interval and return the new value."""
        if isinstance(milliseconds, bool) or not isinstance(milliseconds, int):
            raise TypeError("Gravity interval must be an integer number of milliseconds")
        if milliseconds <= 0:
            raise ValueError("Gravity interval must be positive")
        self.gravity_interval_ms = milliseconds
        return self.gravity_interval_ms

    def hard_drop(self) -> int:
        """Drop the active piece to the lowest legal row and lock it.

        Returns the number of rows the piece traveled.
        """
        if self.paused or self.game_over or self.current_piece is None:
            return 0
        distance = 0
        while self.move(1, 0):
            distance += 1
        self._lock_current_piece()
        return distance

    def rotate_clockwise(self) -> bool:
        """Rotate clockwise if the rotated piece fits at its current position."""
        return self._rotate("clockwise")

    def rotate_counterclockwise(self) -> bool:
        """Rotate counterclockwise if the rotated piece fits."""
        return self._rotate("counterclockwise")

    def snapshot(self) -> dict:
        """Return a detached view of the state for rendering or inspection."""
        return {
            "board": self.board.snapshot(),
            "piece": (
                self.current_piece.matrix.copy()
                if self.current_piece is not None
                else None
            ),
            "position": self.piece_position,
            "lines_cleared": self.lines_cleared,
            "score": self.score,
            "gravity_interval_ms": self.gravity_interval_ms,
            "piece_orientation": (
                self.current_piece.orientation
                if self.current_piece is not None
                else None
            ),
            "paused": self.paused,
            "game_over": self.game_over,
        }

    def _rotate(self, direction: str) -> bool:
        if self.paused or self.game_over or self.current_piece is None:
            return False
        rotated = self.current_piece.copy()
        if direction == "clockwise":
            rotated.rotate_clockwise()
        else:
            rotated.rotate_counterclockwise()
        if not self._can_place(rotated.matrix, self.piece_position):
            return False
        self.current_piece = rotated
        return True

    def _spawn_piece(self) -> None:
        if self.selection_strategy is not None:
            piece = self.selection_strategy.next_piece(self.catalog)
            if not isinstance(piece, Shape):
                raise TypeError("A piece selection strategy must return a Shape")
            self.current_piece = piece.copy()
        else:
            piece = self.piece_factory()
            if isinstance(piece, Shape):
                self.current_piece = piece.copy()
            else:
                self.current_piece = LegacyMatrixShape(piece)

        matrix = self.current_piece.matrix
        if self.spawn_position is None:
            row = 0
            column = max(0, (self.board.width - matrix.shape[1]) // 2)
            self.piece_position = (row, column)
        else:
            self.piece_position = self.spawn_position
        if not self._can_place(matrix, self.piece_position):
            self.game_over = True

    def _can_place(self, matrix, position) -> bool:
        return self.board.can_place(matrix, position)

    def _lock_current_piece(self) -> None:
        if self.current_piece is None or self.game_over:
            return
        self.board.place(self.current_piece.matrix, self.piece_position)
        cleared = self.board.clear_full_rows()
        self.lines_cleared += cleared
        self.score += cleared * self.line_clear_points
        self._spawn_piece()

    @staticmethod
    def _validate_position(position: Position) -> None:
        if (
            not isinstance(position, tuple)
            or len(position) != 2
            or any(isinstance(value, bool) or not isinstance(value, int) for value in position)
        ):
            raise TypeError("spawn_position must be an integer (row, column) tuple")
