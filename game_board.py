"""Board state and cell-level operations for the new ExTetris core."""

from typing import Tuple

import numpy


Position = Tuple[int, int]


class Board:
    """A rectangular grid containing settled piece cells.

    The board knows dimensions and occupied cells. It does not know about
    active pieces, gravity, score, input, or rendering widgets.
    """

    def __init__(self, width: int = 10, height: int = 20):
        for name, value in (("width", width), ("height", height)):
            if isinstance(value, bool) or not isinstance(value, int):
                raise TypeError(f"Board {name} must be an integer")
            if value <= 0:
                raise ValueError(f"Board {name} must be positive")
        self.width = width
        self.height = height
        self._cells = numpy.zeros((self.height, self.width), dtype=bool)

    def reset(self) -> None:
        """Remove all settled cells."""
        self._cells.fill(False)

    def snapshot(self):
        """Return a copy of the settled-cell grid."""
        return self._cells.copy()

    def can_place(self, piece_matrix, position: Position) -> bool:
        """Return whether all occupied piece cells fit at ``position``."""
        self._validate_position(position)
        piece_matrix = numpy.asarray(piece_matrix, dtype=bool)
        if piece_matrix.ndim != 2:
            raise ValueError("Piece matrix must be two-dimensional")
        row_origin, column_origin = position
        for piece_row, cells in enumerate(piece_matrix):
            for piece_column, occupied in enumerate(cells):
                if not occupied:
                    continue
                row = row_origin + piece_row
                column = column_origin + piece_column
                if not (0 <= row < self.height and 0 <= column < self.width):
                    return False
                if self._cells[row, column]:
                    return False
        return True

    def place(self, piece_matrix, position: Position) -> None:
        """Add a piece to the settled grid, rejecting illegal placements."""
        piece_matrix = numpy.asarray(piece_matrix, dtype=bool)
        if not self.can_place(piece_matrix, position):
            raise ValueError("Piece cannot be placed at the requested position")
        row_origin, column_origin = position
        for piece_row, cells in enumerate(piece_matrix):
            for piece_column, occupied in enumerate(cells):
                if occupied:
                    self._cells[row_origin + piece_row, column_origin + piece_column] = True

    def clear_full_rows(self) -> int:
        """Clear complete rows, shift remaining rows down, and return the count."""
        full_rows = numpy.all(self._cells, axis=1)
        cleared = int(numpy.count_nonzero(full_rows))
        if cleared:
            remaining_rows = self._cells[~full_rows]
            empty_rows = numpy.zeros((cleared, self.width), dtype=bool)
            self._cells = numpy.vstack((empty_rows, remaining_rows))
        return cleared

    def holes_created_by(self, shape, position: Position) -> Tuple[Position, ...]:
        """Return newly created hole cells for placing ``shape`` at position.

        A board hole is an empty cell with at least one occupied cell above it
        in the same column. ``position`` is the piece's final landing position;
        this method does not simulate gravity or mutate the board.
        """
        matrix = shape.matrix
        if not self.can_place(matrix, position):
            raise ValueError("Shape cannot be placed at the requested position")

        before = self._hole_cells(self._cells)
        after_cells = self._cells.copy()
        row_origin, column_origin = position
        for piece_row, piece_column in zip(*numpy.nonzero(matrix)):
            after_cells[row_origin + piece_row, column_origin + piece_column] = True
        after = self._hole_cells(after_cells)
        return tuple(sorted(after - before))

    @staticmethod
    def _hole_cells(cells) -> set:
        """Classify empty board cells that have settled cells above them."""
        holes = set()
        height, width = cells.shape
        for column in range(width):
            has_occupied_above = False
            for row in range(height):
                if cells[row, column]:
                    has_occupied_above = True
                elif has_occupied_above:
                    holes.add((row, column))
        return holes

    @staticmethod
    def _validate_position(position: Position) -> None:
        if (
            not isinstance(position, tuple)
            or len(position) != 2
            or any(isinstance(value, bool) or not isinstance(value, int) for value in position)
        ):
            raise TypeError("Position must be an integer (row, column) tuple")

    def __str__(self) -> str:
        """Render a plain-text board for debugging and simple views."""
        lines = []
        for row in self._cells:
            lines.append("".join("■ " if occupied else "· " for occupied in row))
        return "\n".join(lines)
