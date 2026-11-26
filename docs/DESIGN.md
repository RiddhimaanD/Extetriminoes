# ExTetris Design Overview

## Goal

The project is building a configurable Tetris-like engine whose rules can be used independently of a particular display toolkit. A designer configures a variant in JSON; the application layer turns that configuration into a board, shape catalog, piece-selection strategy, engine, and view.

## Architecture

```mermaid
classDiagram
    class GameConfig {
        +controls
        +from_file(path)
        +create_engine()
    }
    class TkGameView {
        +render()
        +bind_controls()
        +schedule_gravity()
    }
    class GameEngine {
        +Board board
        +Shape current_piece
        +move()
        +soft_drop()
        +hard_drop()
        +tick()
        +snapshot()
    }
    class Board {
        +can_place(matrix, position)
        +place(matrix, position)
        +clear_full_rows()
        +snapshot()
        +holes_created_by(shape, position)
    }
    class Shape {
        <<abstract>>
        +occupied_cells_at(orientation)
        +bounding_box_at(orientation)
        +potential_landing_holes_at(orientation)
        +matrix_at(orientation)
    }
    class ShapeCatalog {
        +register(name, factory)
        +create(name)
    }
    class PieceSelectionStrategy {
        <<interface>>
        +next_piece(catalog)
    }
    class WeightedRandomSelectionStrategy {
        +weights
        +probabilities
        +next_piece(catalog)
    }

    GameConfig ..> Board : constructs
    GameConfig ..> ShapeCatalog : constructs
    GameConfig ..> WeightedRandomSelectionStrategy : configures
    GameConfig ..> GameEngine : constructs
    TkGameView --> GameEngine : drives and renders
    GameEngine o-- Board : owns settled state
    GameEngine ..> Board : passes computed matrix for placement
    GameEngine --> Shape : active piece
    GameEngine --> ShapeCatalog : requests next piece
    GameEngine --> PieceSelectionStrategy : delegates choice
    ShapeCatalog ..> Shape : creates
    PieceSelectionStrategy <|.. WeightedRandomSelectionStrategy
    PieceSelectionStrategy ..> ShapeCatalog : selects from
```

### Responsibilities

- **`GameConfig`** reads and validates JSON settings, then builds the runtime objects. It also exposes control bindings for the view.
- **`TkGameView`** translates keyboard input to engine methods, schedules `tick()` using the configured gravity interval, and draws snapshots. It owns no gameplay rules.
- **`GameEngine`** owns game state and coordinates movement, rotation, locking, line clearing, score, pause, reset, and game-over behavior.
- **`Board`** owns settled cells and validates placements, locks cells, clears rows, returns snapshots, and can report newly formed holes for a proposed placement.
- **`Shape`** defines orientation-aware geometry and derives occupied cells, bounding boxes, potential holes, and a Boolean matrix view.
- **`ShapeCatalog`** maps names to factories and creates fresh shape instances.
- **`PieceSelectionStrategy`** selects from a catalog. `WeightedRandomSelectionStrategy` currently implements independent weighted draws with replacement.

## Runtime flow

1. The view loads a `GameConfig` and calls `create_engine()`.
2. The engine asks the selection strategy for a shape from the catalog.
3. The view draws the settled board and active shape from `GameEngine.snapshot()`.
4. A keypress calls an engine action; the view redraws, while the existing gravity deadline remains in place for ordinary movement and rotation.
5. The view's timer calls `tick()`. The engine moves or locks the piece, clears full rows, updates score, and selects the next piece.

## Representation and rules

- Board and shape locations use `(row, column)` coordinates.
- Shape subclasses generate canonical occupied cells from named constructor parameters. The matrix is computed for board interoperability, not used to initialize final assignment pieces.
- Orientation is stored in clockwise quarter turns. Geometry queries can inspect another orientation without mutating the shape.
- A potential shape hole is an empty cell in the shape's bounding box with an occupied shape cell above it in the same column. A board hole uses the same rule against settled cells. The assignment asks for holes produced while landing but does not define a formula; this is the project's explicit interpretation.
- A gravity tick and soft drop each move one row. A blocked downward move locks the piece. Hard drop moves to the lowest legal position and locks it.
- A rotation that does not fit is rejected; the baseline has no wall kicks.
- A blocked spawn ends the game. The default spawn is top-center; JSON may set an exact origin.
- Scoring is 100 points per cleared row. Drops and combos add no bonus points in the baseline.
- The view owns timing. The engine stores a positive gravity interval and processes discrete ticks.

## Distribution design

Each JSON piece entry has a relative weight. Positive weights are normalized by the strategy; zero disables an entry, and omitted catalog names are excluded. Draws are independent with replacement, so repeats are possible. A seed can make a sequence repeatable in the same Python runtime. A bag/cycle strategy may be added later as a separate policy.

## Current scope and limitations

- `game_config.py` currently recognizes `line`, `rectangle`, `l`, and `t`, matching the shape prototypes. The full assignment catalogue still needs named class definitions.
- `PolyominoShape` and `LegacyMatrixShape` are prototype/compatibility adapters, not the final way to define assignment pieces.
- The Tk view is connected to the new engine, but no separate UI framework or settings editor is provided.
- Lock delay, level progression, advanced scoring, wall kicks, preview/hold areas, and a complete extended piece catalog are outside the current baseline.
- The code has not been runtime-tested in this documentation pass; the project owner performs manual testing.

## Catalog expansion update (2026-11-26)

`game_extetrominoes.py` adds 73 named `Extetromino` subclasses. Each class generates occupied cells in its `_canonical_cells()` method from row-run geometry, then inherits orientation, bounding-box, and potential-hole calculations from `Shape`. `orientation_profiles()` exposes the shape, bounding box, and potential holes for all four quarter turns. The factory function builds a named `ShapeCatalog` from IDs 1–73, and JSON configuration can now select any of those names.

The starter module stores 74 rows, but its default selector uses only IDs 1–73. The class catalog follows those 73 selectable pieces and leaves the extra row unresolved. The prototype still requires runtime/manual verification.

## Use cases and extension responsibilities

The class diagram above records the entity/class relationships. This use-case view summarizes the main users and configuration boundary:

```mermaid
flowchart LR
    Designer[Game designer] -->|edits JSON variant| Config[GameConfig]
    Config -->|constructs| Engine[GameEngine]
    Config -->|sets named weights| Strategy[WeightedRandomSelectionStrategy]
    Config -->|registers factories| Catalog[ShapeCatalog]
    Catalog -->|creates subclasses| Shape[Shape hierarchy]
    Strategy -->|selects from| Catalog
    Engine -->|uses| Board[Board]
    Engine -->|requests next piece| Strategy
    Player[Player] -->|keyboard actions| View[TkGameView]
    View -->|calls actions and gravity ticks| Engine
    Engine -->|snapshot| View
```

The designer edits JSON and chooses existing named shape classes and weights; the engine programmer owns rules such as scoring, locking, and gravity. A new shape can be introduced as a `Shape` subclass that supplies canonical occupied-cell geometry; inherited operations provide orientation, bounding boxes, matrices for board interoperability, and potential-hole profiles. A new selection policy can implement `PieceSelectionStrategy` without changing the engine. A different display can consume `GameEngine.snapshot()` and call engine actions without changing board or shape rules. These boundaries let variant authors adjust supported settings while engine programmers concentrate on game dynamics.

## Current implementation status correction (2026-11-26)

Earlier sections above describe the prototype before catalog completion and owner runtime verification; they remain as development history. The current configuration accepts `extetromino_1` through `extetromino_73`, and the shipped example gives each selectable ID positive equal weight. The owner reports that the application runs fine. The 74th starter row remains outside the default selectable range. Runtime evidence and remaining limits are summarized in `FINAL_REPORT.md` and `CONTINUED_DEVELOPMENT_REPORT.md`.
