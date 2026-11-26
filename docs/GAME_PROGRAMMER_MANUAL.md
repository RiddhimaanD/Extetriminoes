# ExTetris Game Programmer's Manual

This manual describes how to create and launch a game variant using the current JSON configuration and Tkinter view. You can change supported settings in JSON without editing the engine's Python source.

## Requirements

- Python 3 with Tkinter available.
- NumPy installed in that Python environment.
- A graphical desktop session for the Tkinter window.

If `tkinter` or `numpy` fails to import, use a Python environment that includes Tk support and install NumPy into that environment before launching.

## Create a variant

1. In the project folder, copy `game_config.example.json` to a new file, for example `my_variant.json`.
2. Open `my_variant.json` in a text editor.
3. Change board dimensions, pieces, weights, gravity speed, scoring, spawn position, seed, or controls.
4. Save the JSON file. Keep commas and quotes valid; invalid settings are reported with the relevant field name when possible.
5. Launch the game with the steps below.

### Configuration example

```json
{
  "version": 1,
  "board": { "width": 10, "height": 20 },
  "spawn_position": null,
  "gravity_interval_ms": 500,
  "line_clear_points": 100,
  "seed": 42,
  "pieces": {
    "line": {
      "type": "line",
      "parameters": { "length": 4 },
      "weight": 1
    },
    "tee": {
      "type": "t",
      "parameters": { "bar_width": 3, "stem_length": 2 },
      "weight": 3
    },
    "square": {
      "type": "rectangle",
      "parameters": { "height": 2, "width": 2 },
      "weight": 0
    }
  },
  "controls": {
    "move_left": "Left",
    "move_right": "Right",
    "soft_drop": "Down",
    "hard_drop": "Space",
    "rotate_clockwise": "Up",
    "rotate_counterclockwise": "Z",
    "toggle_pause": "P",
    "new_game": "N"
  }
}
```

## Configuration reference

### Board and engine

- `board.width`, `board.height`: positive integer cell counts. Defaults are 10 columns and 20 rows.
- `spawn_position`: `null` means top row, horizontally centered. Otherwise provide `[row, column]` for the top-left origin of every new piece. Coordinates start at zero. A piece that cannot fit at this origin ends the game.
- `gravity_interval_ms`: positive integer milliseconds between downward steps. Smaller values make pieces fall faster. The view owns the timer.
- `line_clear_points`: non-negative points awarded per row cleared. The baseline awards 100 for each row.
- `seed`: optional non-negative integer. The same seed and configuration make the piece sequence repeatable in the same Python runtime.
- `version`: currently `1`.

### Piece definitions and weights

The `pieces` object maps designer-chosen names to a shape type, parameters, and relative weight. Names must be unique.

| Type | Parameters | Default |
| --- | --- | --- |
| `line` | `length` | 4 |
| `rectangle` | `height`, `width` | 2, 2 |
| `l` | `height`, `width` | 3, 3 |
| `t` | `bar_width`, `stem_length` | 3, 2 |

Dimensions must be positive integers. L dimensions must each be at least 2. T bar width must be odd and at least 3.

Weights are relative, so they do not need to sum to 1. A line weight of `1` and a tee weight of `3` gives the tee a 75% chance and the line a 25% chance on each draw. A weight of `0` disables that piece. You can omit a piece from `pieces` to make it unavailable. At least one piece must have a positive weight. Draws are independent; the same piece may appear repeatedly.

### Controls

The `controls` object maps these action names to key names:

| Action | Engine behavior |
| --- | --- |
| `move_left` | Move one column left if legal. |
| `move_right` | Move one column right if legal. |
| `soft_drop` | Move one row down; locks if it cannot descend. |
| `hard_drop` | Drop to the lowest legal row and lock. |
| `rotate_clockwise` | Rotate if the result fits at the current position. |
| `rotate_counterclockwise` | Rotate if the result fits at the current position. |
| `toggle_pause` | Pause or resume. |
| `new_game` | Clear the board and start a new game. |

Common key names include `Left`, `Right`, `Up`, `Down`, `Space`, letters such as `Z` and `P`, `Escape`, and `Enter`. Each action must have a unique key. Any omitted action uses its default binding.

## Launch the variant

From the project directory, run:

```sh
python3 game_view.py my_variant.json
```

To launch the example, run:

```sh
python3 game_view.py game_config.example.json
```

The view reads the selected file at startup. Close the window and relaunch after changing the configuration.

## Baseline game rules

- Settled blocks and the active piece cannot overlap or leave the board.
- Gravity advances one row at each timer tick. Left/right keypresses and rotations do not restart the gravity deadline.
- A piece locks when it cannot descend. A hard drop locks immediately at the lowest legal position.
- Full rows clear and the rows above move down.
- Each cleared row adds 100 points. Soft and hard drops do not add points.
- Invalid rotations are rejected; the baseline does not use wall kicks.
- A blocked spawn ends the game. Use the configured new-game key to restart.

## Current limitations

The configuration loader currently exposes four prototype shape types and does not yet contain all 73 assignment pieces. There is no graphical settings editor, next-piece preview, hold area, lock delay, level progression, or advanced scoring. The control mapping is implemented in the Tk view; other view toolkits would need their own key-name mapping and renderer.

The engine and view have not been runtime-tested in this documentation pass. Check the project README for progress and test notes before relying on the current prototype as a final assignment release.

## Install from the source package

The source archive includes a Makefile and shell launcher. After extracting it, open a terminal in the `ExTetris` folder and run:

```sh
make install
cp game_config.example.json my_variant.json
# Edit my_variant.json in a text editor.
make run CONFIG=my_variant.json
```

To build another source archive, run `make package`. The package is a source distribution, not a binary application. On macOS, set `PYTHON` to the Python executable that has working Tkinter support if the default `python3` does not.

## Catalog expansion update (2026-11-26)

The current configuration also accepts the named assignment piece types `extetromino_1` through `extetromino_73`. These use the geometry of the corresponding selectable starter IDs but are instances of named `Shape` subclasses; they take no geometry parameters. For example:

```json
"pieces": {
  "bar_piece": { "type": "extetromino_1", "weight": 1 },
  "tee_piece": { "type": "extetromino_4", "weight": 2 },
  "square_piece": { "type": "extetromino_2", "weight": 1 }
}
```

This update expands the earlier “Current limitations” section, which described the four prototype families before the 73 named classes were added. A 74th row exists in the starter source but is not included by its default selector; it remains excluded until its status is confirmed.

The shipped `game_config.example.json` includes all 73 selectable IDs with equal positive weight. The earlier short JSON snippets are illustrative subsets that show how to disable or favor pieces; they are not the full shipped piece set.

## Current status correction (2026-11-26)

The earlier “Current limitations” paragraph describes the pre-catalog prototype and is retained as history. The current config supports all 73 selectable named classes. The owner reports that the application is running fine. The sample JSON remains the recommended starting point for a variant; no graphical editor is included.
