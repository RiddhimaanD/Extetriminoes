"""Load a designer-authored JSON game variant without editing engine code."""

import json
from collections.abc import Mapping
from math import isfinite
from pathlib import Path
from typing import Dict, Optional, Tuple

from game_board import Board
from game_engine import GameEngine, Position
from game_extetrominoes import EXTETROMINO_CLASSES
from game_piece_selection import WeightedRandomSelectionStrategy
from game_shape import LShape, LineShape, RectangleShape, TShape
from game_shape_catalog import ShapeCatalog


SHAPE_TYPES = {
    "line": LineShape,
    "rectangle": RectangleShape,
    "l": LShape,
    "t": TShape,
}
SHAPE_TYPES.update(
    {
        f"extetromino_{shape_class.piece_id}": shape_class
        for shape_class in EXTETROMINO_CLASSES
    }
)

DEFAULT_CONTROLS = {
    "move_left": "Left",
    "move_right": "Right",
    "soft_drop": "Down",
    "hard_drop": "Space",
    "rotate_clockwise": "Up",
    "rotate_counterclockwise": "Z",
    "toggle_pause": "P",
    "new_game": "N",
}


class GameConfig:
    """Validated game settings parsed from a JSON object or file.

    Supported types include prototype families and the named assignment
    classes ``extetromino_1`` through ``extetromino_73``.
    """

    def __init__(self, data: Mapping):
        if not isinstance(data, Mapping):
            raise ValueError("Configuration root must be a JSON object")
        self._reject_unknown_keys(
            data,
            {
                "version", "board", "spawn_position", "gravity_interval_ms",
                "line_clear_points", "seed", "pieces", "controls",
            },
            "configuration",
        )

        version = self._integer(data.get("version", 1), "version", 1)
        if version != 1:
            raise ValueError("version must be 1")
        self.version = 1

        board_data = data.get("board", {})
        if not isinstance(board_data, Mapping):
            raise ValueError("board must be an object")
        self._reject_unknown_keys(board_data, {"width", "height"}, "board")
        self.board_width = self._integer(board_data.get("width", 10), "board.width", 1)
        self.board_height = self._integer(board_data.get("height", 20), "board.height", 1)

        spawn = data.get("spawn_position")
        if spawn is None:
            self.spawn_position: Optional[Position] = None
        else:
            if not isinstance(spawn, list) or len(spawn) != 2:
                raise ValueError("spawn_position must be null or [row, column]")
            self.spawn_position = (
                self._integer(spawn[0], "spawn_position[0]", 0),
                self._integer(spawn[1], "spawn_position[1]", 0),
            )

        self.gravity_interval_ms = self._integer(
            data.get("gravity_interval_ms", 500), "gravity_interval_ms", 1
        )
        self.line_clear_points = self._integer(
            data.get("line_clear_points", 100), "line_clear_points", 0
        )
        seed = data.get("seed")
        if seed is not None:
            seed = self._integer(seed, "seed", 0)
        self.seed = seed

        pieces = data.get("pieces")
        if not isinstance(pieces, Mapping) or not pieces:
            raise ValueError("pieces must be a non-empty object keyed by piece name")
        self._pieces: Dict[str, Tuple[type, dict, float]] = {}
        positive_weight_exists = False
        total_weight = 0.0
        for name, entry in pieces.items():
            location = f"pieces.{name}"
            if not isinstance(name, str) or not name.strip():
                raise ValueError("Every piece name must be a non-empty string")
            if not isinstance(entry, Mapping):
                raise ValueError(f"{location} must be an object")
            self._reject_unknown_keys(entry, {"type", "parameters", "weight"}, location)

            shape_type = entry.get("type")
            if not isinstance(shape_type, str) or shape_type not in SHAPE_TYPES:
                raise ValueError(
                    f"{location}.type must be a prototype type or extetromino_1 through extetromino_73"
                )
            parameters = entry.get("parameters", {})
            if not isinstance(parameters, Mapping):
                raise ValueError(f"{location}.parameters must be an object")
            parameters = dict(parameters)
            weight = entry.get("weight", 1)
            if isinstance(weight, bool) or not isinstance(weight, (int, float)):
                raise ValueError(f"{location}.weight must be a number")
            try:
                weight = float(weight)
            except (OverflowError, ValueError) as error:
                raise ValueError(f"{location}.weight must be finite and non-negative") from error
            if not isfinite(weight) or weight < 0:
                raise ValueError(f"{location}.weight must be finite and non-negative")
            positive_weight_exists |= weight > 0
            total_weight += weight
            if not isfinite(total_weight):
                raise ValueError("The sum of piece weights must be finite")

            shape_class = SHAPE_TYPES[shape_type]
            factory = lambda cls=shape_class, params=parameters: cls(**params)
            try:
                factory()  # validate shape parameters when loading, not during play
            except (TypeError, ValueError) as error:
                raise ValueError(f"{location}.parameters: {error}") from error
            self._pieces[name] = (shape_class, parameters, weight)

        if not positive_weight_exists:
            raise ValueError("At least one piece must have a positive weight")

        controls = data.get("controls", {})
        if not isinstance(controls, Mapping):
            raise ValueError("controls must be an object")
        self._reject_unknown_keys(controls, set(DEFAULT_CONTROLS), "controls")
        self.controls = dict(DEFAULT_CONTROLS)
        for action, key in controls.items():
            if not isinstance(key, str) or not key.strip():
                raise ValueError(f"controls.{action} must be a non-empty key name")
            self.controls[action] = key.strip()
        used_keys = [key.casefold() for key in self.controls.values()]
        if len(set(used_keys)) != len(used_keys):
            raise ValueError("Each control action must have a unique key")

    @classmethod
    def from_file(cls, path):
        """Read and validate a UTF-8 JSON configuration file."""
        path = Path(path)
        try:
            with path.open("r", encoding="utf-8") as stream:
                data = json.load(stream)
        except json.JSONDecodeError as error:
            raise ValueError(
                f"Invalid JSON in {path} at line {error.lineno}, column {error.colno}: {error.msg}"
            ) from error
        return cls(data)

    def create_engine(self) -> GameEngine:
        """Build a fresh board, shape catalog, strategy, and game engine."""
        catalog = ShapeCatalog()
        weights = {}
        for name, (shape_class, parameters, weight) in self._pieces.items():
            catalog.register(
                name,
                lambda cls=shape_class, params=parameters: cls(**params),
            )
            weights[name] = weight

        return GameEngine(
            board=Board(width=self.board_width, height=self.board_height),
            catalog=catalog,
            selection_strategy=WeightedRandomSelectionStrategy(weights, seed=self.seed),
            spawn_position=self.spawn_position,
            gravity_interval_ms=self.gravity_interval_ms,
            line_clear_points=self.line_clear_points,
        )

    @staticmethod
    def _integer(value, location: str, minimum: int) -> int:
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError(f"{location} must be an integer")
        if value < minimum:
            raise ValueError(f"{location} must be at least {minimum}")
        return value

    @staticmethod
    def _reject_unknown_keys(value: Mapping, allowed: set, location: str) -> None:
        unknown = set(value) - allowed
        if unknown:
            names = ", ".join(sorted(str(name) for name in unknown))
            raise ValueError(f"Unknown setting(s) in {location}: {names}")
