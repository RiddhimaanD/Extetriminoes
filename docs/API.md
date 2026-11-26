# ExTetris API Reference

This reference describes the current modules under `Developer/Tetris`. The unused starter `engine.py`, `board.py`, and `shape.py` modules have been removed; their role in the earlier attempts remains in the continued-development and AI usage reports. `allextetrominoes.py` remains because the engine's compatibility factory and catalog adapter still import it. New gameplay APIs are in the `game_*.py` modules.

## `game_config.py`

### `GameConfig(data)`

Create a validated configuration from a Python mapping.

### `GameConfig.from_file(path) -> GameConfig`

Load UTF-8 JSON from `path`. Malformed JSON raises `ValueError` with line and column. Invalid settings raise `ValueError` describing the setting where possible.

### `GameConfig.create_engine() -> GameEngine`

Create a fresh `Board`, `ShapeCatalog`, `WeightedRandomSelectionStrategy`, and `GameEngine` using the loaded configuration. `GameConfig.controls` is a dictionary mapping action names to key names for the view.

Supported configuration fields are demonstrated in [`../game_config.example.json`](../game_config.example.json):

| Field | Meaning | Default |
| --- | --- | --- |
| `version` | Configuration format version; currently `1` | `1` |
| `board.width`, `board.height` | Positive integer board dimensions | `10`, `20` |
| `spawn_position` | `null` for top-center, or `[row, column]` | `null` |
| `gravity_interval_ms` | Positive integer interval consumed by the view | `500` |
| `line_clear_points` | Non-negative points per cleared row | `100` |
| `seed` | Optional non-negative integer for selection reproducibility | `null` |
| `pieces` | Name-keyed map of type, parameters, and relative weight | Required |
| `controls` | Optional action-to-key-name overrides | Standard defaults |

Current piece types and parameters:

| Type | Parameters |
| --- | --- |
| `line` | `length` (positive integer; default `4`) |
| `rectangle` | `height`, `width` (positive integers; defaults `2`, `2`) |
| `l` | `height`, `width` (integers at least `2`; defaults `3`, `3`) |
| `t` | `bar_width` (odd integer at least `3`; default `3`), `stem_length` (positive integer; default `2`) |

Supported control actions are `move_left`, `move_right`, `soft_drop`, `hard_drop`, `rotate_clockwise`, `rotate_counterclockwise`, `toggle_pause`, and `new_game`. Key names are translated by `TkGameView`.

## `game_engine.py`

### `GameEngine(...)`

Constructor parameters:

- `board=None`: uses a default 10 by 20 `game_board.Board`.
- `piece_factory=None`: transitional zero-argument factory returning a `Shape` or matrix. The default uses the starter catalogue with indices 1 through 7.
- `extetromino_distribution=range(1, 8)`: starter compatibility selection sequence; repeated indices increase chance.
- `catalog` and `selection_strategy`: provide both to use the new path. `selection_strategy.next_piece(catalog)` must return a `Shape`.
- `spawn_position=None`: default top-center spawn, or an exact integer `(row, column)` origin.
- `gravity_interval_ms=500`: positive integer exposed for the view's timer.
- `line_clear_points=100`: non-negative points for each cleared row.

Do not supply both `piece_factory` and the catalog/strategy pair. The catalog and strategy must either both be supplied or both omitted.

Public methods:

| Method | Behavior / result |
| --- | --- |
| `new_game()` | Clear board, score, and line count; resume and spawn a fresh piece. |
| `toggle_pause() -> bool` | Toggle pause unless game over; return the current pause state. |
| `move(row_delta, column_delta) -> bool` | Move if legal; never locks. Deltas must be integers. |
| `move_left()`, `move_right() -> bool` | Horizontal movement helpers. |
| `move_down()`, `soft_drop() -> bool` | Move down one row; if blocked, lock and spawn. Returns whether it moved a row. |
| `tick() -> bool` | One gravity step; call from the view timer. |
| `hard_drop() -> int` | Move to the lowest legal row, lock, and return the distance. |
| `rotate_clockwise()`, `rotate_counterclockwise() -> bool` | Rotate if the new orientation fits at the same position; no wall kicks. |
| `set_gravity_interval(milliseconds) -> int` | Set and return the positive timer interval. |
| `snapshot() -> dict` | Return detached board and piece matrices plus game state. |

Snapshot keys: `board`, `piece`, `position`, `lines_cleared`, `score`, `gravity_interval_ms`, `piece_orientation`, `paused`, and `game_over`. Matrix values are NumPy Boolean arrays.

## `game_board.py`

### `Board(width=10, height=20)`

Owns the settled-cell grid. Width and height must be positive integers.

- `reset()`: empty the board.
- `snapshot()`: return a detached NumPy Boolean array shaped `(height, width)`.
- `can_place(piece_matrix, position) -> bool`: check board bounds and overlap.
- `place(piece_matrix, position)`: place an allowed matrix; raises `ValueError` when it cannot fit.
- `clear_full_rows() -> int`: clear complete rows, shift remaining rows down, return rows cleared.
- `holes_created_by(shape, position) -> tuple`: report new board hole coordinates for a valid final placement. It does not mutate the board or simulate gravity.

## `game_shape.py`

### `Shape`

Abstract base class. Subclasses implement `_canonical_cells()`. Public properties include current `orientation`, `occupied_cells`, `bounding_box`, `potential_landing_holes`, and computed `matrix`.

Non-mutating geometry methods accept an optional clockwise quarter-turn count:

- `occupied_cells_at(orientation=None)`
- `bounding_box_at(orientation=None)`
- `matrix_at(orientation=None)`
- `potential_landing_holes_at(orientation=None)`

`rotate_clockwise()` and `rotate_counterclockwise()` mutate the shape's orientation and return the shape. `copy()` returns a copy.

### Current prototype subclasses

- `LineShape(length=4, orientation=0)`
- `RectangleShape(height=2, width=2, orientation=0)`
- `LShape(height=3, width=3, orientation=0)`
- `TShape(bar_width=3, stem_length=2, orientation=0)`

`PolyominoShape(cells, orientation=0)` is a data-driven prototype; `LegacyMatrixShape(matrix, orientation=0)` adapts starter matrices. Neither is the intended final constructor for assignment ExTetrominoes.

## `game_shape_catalog.py`

- `ShapeCatalog(definitions=())`: optional iterable of `(name, factory)` pairs.
- `register(name, factory)`: register a non-empty unique name and callable factory.
- `names() -> tuple`: return names in registration order.
- `create(name) -> Shape`: create a fresh shape and check the factory result.
- `from_legacy_extetrominoes(indices=range(1, 74))`: transitional conversion from the starter matrix catalogue.

## `game_piece_selection.py`

### `PieceSelectionStrategy`

Abstract policy interface: `next_piece(catalog) -> Shape`.

### `WeightedRandomSelectionStrategy(weights, seed=None)`

`weights` maps catalog names to finite, non-negative real values. Weights are relative and need not sum to one. Zero-weight entries are disabled; omitted catalog names are excluded. At least one weight must be positive. `probabilities` returns a normalized copy of the mapping; `weights` returns a copy of configured weights. Each call to `next_piece(catalog)` draws independently with replacement and asks the catalog to create the selected piece.

## `game_view.py`

- `TkGameView(root, config, engine=None)`: create the Tk interface, bind configured actions, render snapshots, and drive gravity through `root.after`.
- `main(config_path="game_config.example.json")`: launch the view with a JSON configuration.

Launch from the project directory with `python3 game_view.py game_config.example.json`.

## Catalog expansion update (2026-11-26)

[`game_extetrominoes.py`](../game_extetrominoes.py) now defines `Extetromino1` through `Extetromino73`, each as a `Shape` subclass that generates its geometry from class code. Each instance exposes `piece_id`, `name`, and `orientation_profiles()`. `build_extetromino_catalog(indices=range(1, 74))` registers these classes as factories named `extetromino_1` through `extetromino_73`. `GameConfig` accepts those names as JSON `type` values with no geometry parameters; the four parametric prototype types remain available too.

The starter source contains 74 matrix rows, while its default selection range makes only IDs 1–73 selectable. The class catalog follows the stated 73-piece scope and leaves row 74 out pending confirmation.
