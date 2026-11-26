# ExTetris Assignment Progress

This README tracks the assignment work as it progresses. Each completed step will add its findings, decisions, and any open questions here.

## Assignment goal

Design and develop an extensible Tetris-like game engine that lets a game designer configure or extend game variants without needing programming expertise. The deliverable is expected to include the engine, build and run instructions, and design/API/Game Programmer's Manual documentation.

## Progress

| Step | Status | Summary |
| --- | --- | --- |
| 1. Inspect and copy starter code | Complete | Transcribed the PDF appendix into `engine.py`, `board.py`, `shape.py`, and `allextetrominoes.py`. |
| 2. Define concrete goals | Complete | Recorded the engine capabilities, piece/distribution requirements, designer experience, and delivery/documentation acceptance checks below. |
| 3. Design class structure | Complete | Wired `GameEngine` to `Board`, `ShapeCatalog`, and the `PieceSelectionStrategy` interface; documented the class roles and relationships in UML. |
| 4. Prototype piece representation | Complete | Prototyped generated line, rectangle, L, and T shapes; settled constructor, orientation, bounding-box, and shape/board hole-classification contracts. |
| 5. Design piece distribution | Complete | Implemented `WeightedRandomSelectionStrategy` using named relative weights, zero-weight exclusion, normalized probability reporting, and optional seeding. |
| 6. Implement engine foundation | Complete | Added engine rules and connected a Tkinter view that renders snapshots, maps controls, and schedules gravity ticks. |
| 7. Add designer configuration | Complete | Added a validated JSON configuration loader, example variant file, and builder for board, shape catalog, weighted policy, engine settings, and controls. |
| 8. Document design and API | Not started |  |
| 9. Maintain AI usage report | Not started |  |
| 10. Package and review | Not started |  |

## Step 1: Starter code inspection

The assignment's appendices show a small Python/Tkinter reference implementation divided into three main responsibilities:

- **`engine.py` / `TetrisEngine`** owns the game loop and user interface. It configures the board, binds keyboard controls, moves and rotates the current piece, detects collisions, locks pieces, clears full rows, tracks score and speed, and starts the next piece.
- **`board.py` / `Board`** stores occupied cells in a Boolean NumPy array. It renders the board and provides operations to insert/remove a shape and check collisions against the board edges and occupied cells.
- **`shape.py` / `Shape`** wraps a piece matrix and provides horizontal/vertical flips, transpose, rotations, and text rendering.
- **`allextetrominoes`** supplies the piece definitions and a selection function. The sample engine chooses an item from a distribution list; repeating an item in that list increases its chance of selection.

### Initial findings

1. The sample is a useful behavioral reference, but the game engine, Tkinter presentation, and game rules are tightly coupled in `TetrisEngine`.
2. The board and shape APIs operate directly on NumPy matrices. The assignment's target design should replace the matrix-as-definition approach with shape-oriented classes and properties such as bounding boxes and orientation-dependent holes.
3. Piece selection is currently controlled by a repeated-index list. A separate, configurable distribution strategy is a stated design goal.
4. The assignment describes the code as a quick example and explicitly leaves the class hierarchy and constructor design as engineering choices.
5. The Python files were not provided separately, so the four modules now in this folder were transcribed from the PDF's printed listings. Compare them with separate instructor-provided source files if those become available.

### Open questions / follow-up

- Compare the transcribed files with any separate instructor-provided `.py` files if you receive them.
- Check the assignment submission date with Moodle or the instructor; the PDF's “21 Oct” date conflicts with its November 2026 document date.

## Decisions

The new game core is being built independently of the Tkinter starter. New modules (`game_engine.py`, `game_board.py`, and `game_shape.py`) hold the new design while the original modules remain as a reference implementation.

## Runtime and dialog fixes

- The original `.venv` uses Python 3.9 with Tk 8.5. On this Mac, Tk 8.5 created a blank game window; a standalone Tk label was also blank.
- A separate `.venv-modern` uses Homebrew Python 3.13.18 with Tk 9.1. The board rendered when the game was launched from this environment.
- On Tk 9.1, the starter's `simpledialog.Dialog` call raised `TclError: invalid command name "::tk::unsupported::MacWindowStyle"` when game over occurred. The dialog calls were removed: game over is shown in the board, update/drop callbacks stop, and **New Game** resets and restarts them. The About text is shown in the board and closes with Return or Escape.
- Verified: the updated game window displays under Tk 9.1, and `engine.py` passes `py_compile`. Full gameplay and game-over interaction still need manual testing.

## Starter files copied

- [`engine.py`](engine.py): Tkinter game engine and controls.
- [`board.py`](board.py): NumPy board, rendering, shape placement, and collision handling.
- [`shape.py`](shape.py): Matrix shape operations and rotations.
- [`allextetrominoes.py`](allextetrominoes.py): Piece catalogue and random selection helper.

The user is testing the starter files manually. Codex has only performed the checks listed above.

## Step 2: Concrete goals and acceptance checks

### Product goal

Deliver a reusable ExTetris engine and a clear way to create a game variant. A game designer should be able to choose settings and produce a runnable variant by following the Game Programmer's Manual, without having to write or understand Python code.

### Engine behavior

- Start a game on a configurable rectangular board, with 10 columns by 20 rows as the default.
- Spawn pieces at a configurable position and advance them through automatic gravity.
- Support moving pieces left and right, rotating them, soft dropping, and hard dropping.
- Prevent pieces from overlapping settled blocks or leaving the board.
- Lock pieces when they land, clear each completed row, and move the rows above down.
- Track cleared rows and end the game when a new piece cannot enter the board.
- Let the player pause, start a new game, and change the configured speed.

### Piece and distribution requirements

- Support classic tetrominoes and the extended pieces represented in the assignment's 73-piece catalogue.
- Define pieces through a class hierarchy and shape-related properties, including bounding boxes and orientation-dependent holes; do not require each piece to be initialized as a hard-coded matrix.
- Let a game designer configure which piece types may appear and their relative probabilities through a dedicated distribution policy. Repeating IDs in a sampling list is not an acceptable final distribution interface.

### Game designer experience

- Expose understandable settings for board dimensions, piece set, piece probabilities, starting position, speed, and controls where supported.
- Make invalid or contradictory settings understandable to the designer.
- Provide a documented path from choosing settings to building and launching the variant without requiring edits to engine source code.

### Delivery and documentation checks

- Include source code, dependency/setup details, and straightforward build/run instructions.
- Include design documentation with UML-style diagrams, API documentation, and the Game Programmer's Manual.
- Include the AI use report with prompts and responses verbatim, interpretation, plan, implementation, results, modifications/research, and outcome trade-offs.
- Explain the effort with AI assistance and compare it with the expected effort without AI assistance.

### Scope note

These checks define what the finished assignment should demonstrate. The class hierarchy, piece representation, distribution algorithm, and configuration format remain open design choices for Steps 3–5.

## Step 3: Class structure discussion

### Agreed boundary: engine and view

The `GameEngine` owns game rules and state. A separate view will own drawing, keyboard bindings, and the timer that calls the engine. This keeps the game rules independent of Tkinter.

### First class: `GameEngine`

The initial implementation is in [`game_engine.py`](game_engine.py). It composes a `Board` and a piece factory, tracks the active piece and game state, and exposes methods for movement, rotation, gravity ticks, hard drops, pause, reset, and state snapshots. The view can schedule `tick()` and redraw from `snapshot()`; the engine creates no windows, timers, or key bindings.

The engine supports the catalog/strategy path as well as the earlier factory path for compatibility. The default no-argument behavior still uses the starter catalogue; to use the new class-based catalogue, pass a catalog and a selection strategy.

### Second class: `Board`

The new core `Board` is in [`game_board.py`](game_board.py); the original starter `board.py` remains unchanged. The core board owns settled-cell state and is responsible for validating placements, placing cells, clearing complete rows, resetting, and returning a detached grid snapshot. `GameEngine` delegates those board operations rather than reaching into the board's storage.

### Third class: `Shape`

The coordinate-based base class and initial parametric subclasses are in [`game_shape.py`](game_shape.py). Subclasses generate their canonical occupied cells; the base class applies orientation and derives occupied cells and the bounding box. Its Boolean `matrix` is a computed compatibility view, not the stored piece definition. `LegacyMatrixShape` adapts the starter catalogue until that catalogue is replaced.

### Fourth class: `ShapeCatalog`

[`game_shape_catalog.py`](game_shape_catalog.py) stores named shape factories and creates fresh shape instances. This keeps the definition of available shapes separate from the policy that chooses the next shape. `PolyominoShape` in `game_shape.py` is a generic coordinate-defined prototype; Step 4 is moving the final piece representation toward classes that generate geometry from named parameters. The catalog is not yet populated with the assignment's full 73-piece set.

The catalog also has a transitional `from_legacy_extetrominoes()` constructor. It imports the starter catalogue and converts each available matrix into occupied coordinates before registering it as a `PolyominoShape`. This bridge is temporary: final assignment pieces should follow the class-generated approach if the instruction against initializing pieces from matrices or other raw data is read strictly.

### Fifth class: `PieceSelectionStrategy`

[`game_piece_selection.py`](game_piece_selection.py) defines the strategy interface: `next_piece(catalog)` returns a `Shape`. `GameEngine` accepts a catalog and strategy together, calls the strategy whenever it needs a new piece, and checks that the result is a `Shape`. `WeightedRandomSelectionStrategy` is the first concrete policy, designed in Step 5.

### Wiring and compatibility

- `GameEngine` owns or receives a `Board`; it asks the board whether a piece's computed matrix view fits, and uses the board to lock pieces and clear rows.
- `GameEngine` holds the current `Shape`, whose coordinates and bounding box produce the matrix view consumed by the current `Board` API.
- For the new path, `GameEngine` receives a `ShapeCatalog` plus a `PieceSelectionStrategy`; the strategy selects from that catalog. Supplying only one of these two dependencies is rejected.
- The old `piece_factory` argument remains as a transition path. If it returns a matrix, the engine wraps it in `LegacyMatrixShape`. The original `board.py`, `shape.py`, and `allextetrominoes.py` remain unmodified references.

### Proposed class relationships

This diagram shows the wired core and the planned UI boundary. The new catalog/strategy path is implemented; concrete selection policies and the view are later work.

```mermaid
classDiagram
    class GameEngine {
        +Board board
        +Shape current_piece
        +move()
        +rotate_clockwise()
        +soft_drop()
        +tick()
        +hard_drop()
        +set_gravity_interval(milliseconds)
        +new_game()
        +score
        +snapshot()
    }
    class Board {
        +width
        +height
        +can_place()
        +place()
        +clear_full_rows()
        +holes_created_by(shape, position)
        +snapshot()
    }
    class Shape {
        <<abstract>>
        +orientation
        +occupied_cells
        +bounding_box
        +potential_landing_holes_at(orientation)
        +rotate_clockwise()
    }
    class LineShape
    class RectangleShape
    class LShape
    class TShape
    class PolyominoShape
    class ShapeCatalog {
        +register(name, factory)
        +names()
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
    class View {
        <<planned>>
        +render(snapshot)
        +schedule_tick()
        +handle_input()
    }

    GameEngine o-- Board : owns state
    GameEngine --> Shape : active piece
    GameEngine --> ShapeCatalog : requests pieces from
    GameEngine --> PieceSelectionStrategy : delegates selection
    Shape <|-- LineShape
    Shape <|-- RectangleShape
    Shape <|-- LShape
    Shape <|-- TShape
    Shape <|-- PolyominoShape
    ShapeCatalog ..> Shape : creates
    PieceSelectionStrategy <|.. WeightedRandomSelectionStrategy
    PieceSelectionStrategy ..> ShapeCatalog : selects from
    View ..> GameEngine : controls and reads
```

The prototype hierarchy includes parameterized `LineShape`, `RectangleShape`, `LShape`, and `TShape` examples, plus the coordinate-defined `PolyominoShape` exploration. It does not yet define all assignment pieces as domain-specific classes. `LegacyMatrixShape` is a temporary adapter and is omitted from the target diagram.

### Step 3 outcome

- Use `Shape` as the common interface and define final ExTetrominoes as named classes (or subclasses of shape-family classes) whose constructors take meaningful parameters and generate their geometry. Do not make a matrix or a raw coordinate list the public initializer for assignment pieces. `PolyominoShape(cells=...)` is retained only as a prototype/legacy bridge, not the final piece-definition mechanism.
- Keep the selection policy behind `PieceSelectionStrategy`; Step 5 selects independent weighted draws as the first concrete policy.
- Keep the view outside the core and dependent on the engine snapshot API. The exact toolkit and controls are later presentation decisions.
- Step 3's class responsibilities, dependencies, compatibility path, and UML are complete. Remaining gameplay semantics (including the assignment's hole property and rotation/spawn rules) are captured below for Step 4 and Step 6 rather than left as structural blockers.

## Step 4: Piece representation prototype

### Settled representation decisions

- **Piece definition:** `Shape` is abstract. Concrete shape classes generate canonical occupied cells from named constructor parameters. The computed Boolean matrix remains an interoperability view for `Board`; it is not an initializer or source of truth.
- **Prototype families:** `LineShape(length)`, `RectangleShape(height, width)`, `LShape(height, width)`, and `TShape(bar_width, stem_length)` demonstrate straight, filled, and asymmetric forms. The full 73-piece catalogue will use named piece classes/subclasses, rather than raw matrices or coordinate lists, in the later implementation step.
- **Constructor rules:** dimensions must be positive integers (with the L arms at least 2; the T bar odd and at least 3). Orientation must be an integer number of quarter turns. Inputs are rejected rather than silently truncated.
- **Orientation:** orientations are clockwise quarter turns from the canonical class shape. `occupied_cells_at`, `bounding_box_at`, `matrix_at`, and `potential_landing_holes_at` accept an orientation and do not mutate the instance. The corresponding current-state properties remain convenient; rotation methods mutate orientation.
- **Bounding box:** for each orientation, normalize occupied coordinates to a tight zero-based rectangle and return `(height, width)`.
- **Shape potential holes:** because the assignment gives no formula, use an explicit geometric rule: an empty cell inside the current orientation's bounding box is a potential hole if an occupied shape cell exists above it in the same column. `potential_landing_holes_at()` returns normalized shape coordinates.
- **Board holes created:** `Board.holes_created_by(shape, position)` reports empty board cells that meet the same rule after placement but did not meet it before. It takes the final placement, returns board coordinates, and does not mutate the board or simulate gravity.

Representative expected geometry under this contract:

| Prototype | Orientation | Bounding box `(height, width)` | Potential landing holes |
| --- | ---: | ---: | --- |
| `LineShape(length=4)` | 0 | `(1, 4)` | `()` |
| `LineShape(length=4)` | 1 | `(4, 1)` | `()` |
| `RectangleShape(height=2, width=3)` | 1 | `(3, 2)` | `()` |
| `LShape(height=2, width=3)` | 0 | `(2, 3)` | `()` |
| `LShape(height=2, width=3)` | 1 | `(3, 2)` | `((1, 1), (2, 1))` |
| `TShape(bar_width=3, stem_length=2)` | 0 | `(3, 3)` | `((1, 0), (2, 0), (1, 2), (2, 2))` |
| `TShape(bar_width=3, stem_length=2)` | 1 | `(3, 3)` | `((2, 0), (2, 1))` |

For example, `LShape` generates an asymmetric piece from height and width. At orientation 0 it has no potential landing holes under the selected rule. Rotating it clockwise changes the box and creates two shadowed cells:

```python
piece = LShape(height=2, width=3)
piece.bounding_box_at(0)                   # (2, 3)
piece.potential_landing_holes_at(0)        # ()
piece.bounding_box_at(1)                   # (3, 2)
piece.potential_landing_holes_at(1)        # ((1, 1), (2, 1))
```

The assignment's only mention asks for holes produced while landing in different orientations but gives no calculation. The selected rule above is an explicit project interpretation that can be explained and changed if the instructor clarifies it. The table records expected outcomes from the prototype geometry; they have not been runtime-tested. The data-driven `PolyominoShape` remains transitional; final catalogue entries should follow the class-generated approach. Step 4 is complete as a representation design and prototype; manual runtime checks can be done before Step 6 integrates all pieces into the engine.

## Step 5: Piece distribution

### Policy decision

Use independent weighted random draws with replacement. This supports designer-controlled relative likelihoods directly and is simple to explain. A bag/cycle would guarantee piece variety but would make probabilities apply to a batch rather than each draw; that behavior is outside the first policy.

[`WeightedRandomSelectionStrategy`](game_piece_selection.py) implements the policy through the `PieceSelectionStrategy` interface:

- Configuration is a mapping from catalog names to finite, non-negative relative weights. Weights need not sum to 1; the strategy normalizes them for reporting through its `probabilities` property.
- Positive weights participate in each draw. A zero weight explicitly disables that catalog entry; a name omitted from the mapping is also excluded.
- At least one weight must be positive. Negative, infinite, NaN, non-numeric weights, blank names, and weighted names missing from the catalog produce clear errors.
- Each draw is independent. Consecutive repeats are allowed, and the strategy does not promise a particular mix over a short run.
- An optional seed makes the sequence repeatable in the same Python runtime, which helps reproduce a game session or manual bug report.
- The strategy asks `ShapeCatalog` to create the selected named class. `GameEngine` already accepts the catalog and strategy together, so this policy can now drive the new class-generated piece path.

Example configuration:

```python
catalog = ShapeCatalog([
    ("line", lambda: LineShape(length=4)),
    ("tee", lambda: TShape(bar_width=3, stem_length=2)),
    ("square", lambda: RectangleShape(height=2, width=2)),
])
strategy = WeightedRandomSelectionStrategy(
    {"line": 1, "tee": 3, "square": 0},
    seed=42,
)
engine = GameEngine(catalog=catalog, selection_strategy=strategy)
```

The probabilities reported for this example are 0.25 for `line`, 0.75 for `tee`, and 0 for `square`. The old repeated-index list remains only in the starter-compatible factory path; the new strategy does not use repeated IDs. Step 5's policy and interface are complete. Designer-facing serialization and controls for editing these weights belong to Step 7. The strategy has not been runtime-tested.

## Step 6: Engine foundation

The UI-independent engine in [`game_engine.py`](game_engine.py) supports the initial playable rules around the new `Board`, `ShapeCatalog`, and selection strategy. [`game_view.py`](game_view.py) connects it to Tkinter without moving game rules into the view:

- Move left/right and by integer row/column deltas only when the destination is legal; board bounds and settled cells block movement.
- Rotate clockwise or counterclockwise only if the rotated shape fits at its current position. The baseline has no wall kicks; a blocked rotation leaves the piece unchanged.
- `soft_drop()` and gravity `tick()` each advance one row and lock the piece when it cannot descend. `hard_drop()` advances to the lowest legal row, locks, clears rows, then spawns the next piece.
- Full rows are cleared by `Board`; `lines_cleared` accumulates. Scoring is intentionally simple: **100 points per cleared row**, with no multiplier, combo, soft-drop, or hard-drop bonus.
- A new piece spawns at row 0 and horizontal center by default. `spawn_position=(row, column)` configures an exact origin. If the piece cannot fit at its spawn position, `game_over` becomes true and gameplay actions stop.
- `set_gravity_interval(milliseconds)` stores the positive interval for the view's timer. The engine does not create or schedule a timer; `TkGameView` reads the interval and calls `tick()` through `root.after`.
- Pause blocks movement and gravity. `new_game()` clears the board, score, line count, pause/game-over state, and spawns a new piece while preserving board, piece source, spawn settings, score rule, and gravity interval.
- `snapshot()` returns detached board/piece matrices and includes position, orientation, score, line count, pause/game-over state, and gravity interval.
- `TkGameView` redraws settled and active cells from each snapshot, shows score and status, translates configured keyboard bindings into engine method calls, and cancels/resumes its timer when pause/game-over state changes.

The board validates positive integer dimensions, integer positions, and two-dimensional piece matrices. Rotations at edges fail without kicks by design; blocked spawns end the game. The compatibility factory path remains available, while the new API uses a catalog and strategy. Lock delay, levels/speed progression, and richer scoring remain outside the baseline. No tests have been run.

## Step 7: Designer configuration

[`game_config.py`](game_config.py) loads a JSON settings file into a validated `GameConfig`. Designers can copy [`game_config.example.json`](game_config.example.json) and change values without editing Python source. `GameConfig.from_file(path)` reports the invalid setting path where possible, and `create_engine()` constructs the board, named shape catalog, weighted selection strategy, and `GameEngine` together.

The configuration supports:

- Board width and height.
- Named piece entries with a supported shape type, constructor parameters, and a relative weight. Weight `0` disables an entry; at least one entry must have a positive weight.
- An optional spawn origin, gravity interval, per-line score, and random seed.
- Key names for the standard game actions. `GameConfig.controls` exposes these bindings to the view; `TkGameView` maps common names such as `Left` and `Space` to Tk events.

Current configuration shape types are `line`, `rectangle`, `l`, and `t`, matching the prototype classes. The final 73-piece class catalog must be added when the piece implementation expands. Invalid keys, shape types, dimensions, weights, and duplicate control key names are rejected with configuration-oriented errors.

Launch the configured Tkinter view from the project folder:

```sh
python3 game_view.py game_config.example.json
```

Use a Python environment with Tkinter available. To load a different variant, pass its JSON file path. Basic use from an application entry point:

```python
from game_config import GameConfig

config = GameConfig.from_file("game_config.example.json")
engine = config.create_engine()
controls = config.controls  # the view maps these to input events
```

Step 7's configuration model and engine builder are in place. A graphical settings editor can be considered later; JSON is the current designer settings interface.

## Design decisions to make

These decisions remain for later steps; they no longer block the class-structure milestone. Items listed as decided record the current foundation and can be revisited if implementation reveals a problem.

### Decided so far

- Keep game rules independent of the UI toolkit; a view will call the engine and render snapshots.
- Represent board locations and shape cells as `(row, column)` coordinates; board storage uses rows and columns, with a computed matrix view for compatibility.
- Store shape orientation as quarter turns and derive rotated cells and the tight bounding box from canonical coordinates.
- Separate the set of available shape definitions (`ShapeCatalog`) from next-piece selection and probability policy.
- Represent final extetrominoes as named catalog entries created by piece classes/subclasses; the generic coordinate-defined shape is a transitional adapter only.
- Define `PieceSelectionStrategy.next_piece(catalog) -> Shape`; the engine receives the catalog and strategy together and validates returned pieces.
- Keep `GameEngine` backward-compatible with a factory adapter while the starter catalogue is being replaced.
- Use a baseline score of 100 points per cleared row. Drops do not score extra points.
- Reject rotations that do not fit at the current position; do not apply wall kicks in the baseline.
- Spawn at the top row centered by default, allow an explicit spawn origin, and end the game if that origin is blocked.
- Let the view own the timer; the engine exposes a positive gravity interval and processes discrete `tick()` calls.
- Use versioned JSON for designer settings, with named shape entries, relative weights, optional seed, board and engine settings, and abstract action-to-key bindings.

### Still to decide

- **Shape catalogue metadata:** whether catalog entries need color, category, or other display/designer metadata in addition to name and factory.
- **Hole classification use:** the selected potential-hole formula is documented in Step 4; decide later whether holes affect scoring, rules, or only designer-facing classification.
- **Optional advanced rotation:** whether later variants may enable wall kicks or other adjustment offsets beyond the baseline reject-on-collision behavior.
- **Optional advanced spawn:** whether later variants should support hidden rows or alternate blocked-spawn rules.
- **Board contract:** whether board dimensions can change after construction, whether snapshots are writable copies or read-only values, and what errors invalid placements should produce.
- **Configuration presentation:** whether to add a graphical settings editor beyond the current JSON file and how the view turns abstract key names into platform events.
- **Engine state/API:** how state changes/events are exposed to a view; baseline score, soft-drop scoring, reset behavior, and gravity ownership are defined in Step 6.
- **Rules and timing:** level-based speed progression, lock delay, and any game-over or restart rules beyond the current baseline.
- **Designer configuration:** file format and schema, defaults, validation rules, error messages, and how settings map to the catalog and distribution policy without editing Python source.
- **Presentation and controls:** which UI toolkit to use, what controls are configurable, and how rendering, timers, and input remain outside the core engine.
- **Extension and delivery API:** public module/API names, plugin or registration mechanism for custom pieces/rules, and what compatibility (if any) to retain with the starter modules.
- **Documentation and packaging:** dependency and launch approach, API/UML format, contents of the Game Programmer's Manual, and how the required AI-use report records prompts, implementation, results, and trade-offs.

## Progress updates

### 2026-11-26: Gravity timer input fix

Repeated movement and rotation keypresses previously restarted the full gravity timer interval, which could postpone the next fall indefinitely. `TkGameView` now leaves the existing timer alone for movement and rotation. Pause, restart, and hard drop still resynchronize it. This update supplements the earlier Step 6 view documentation above.

### 2026-11-26: Step 8 documentation set

Added the current architecture and UML, public module/API reference, and Game Programmer's Manual. The docs index is [`docs/README.md`](docs/README.md); the individual documents are [`docs/DESIGN.md`](docs/DESIGN.md), [`docs/API.md`](docs/API.md), and [`docs/GAME_PROGRAMMER_MANUAL.md`](docs/GAME_PROGRAMMER_MANUAL.md). They describe the current prototype honestly, including the four configured shape families and the untested runtime status. This records Step 8 progress without rewriting the earlier README sections.

### 2026-11-26: Step 9 AI usage report

Created [`AI_USAGE_REPORT.md`](AI_USAGE_REPORT.md) with the 38 accessible project turns, preserving user prompts and assistant commentary/final responses verbatim. The report also records interpretation, plans, implementation, research/checks, results, and trade-offs. Future turns will be appended there as the project continues; this progress entry supplements the earlier README notes.

### 2026-11-26: Step 10 package and review

Added `requirements.txt`, `run_game.sh`, a `Makefile`, and `package_source.py`; generated the source archive at `dist/ExTetris-prototype-source.zip`. Added install/package instructions and [`docs/RELEASE_REVIEW.md`](docs/RELEASE_REVIEW.md). The review found the package is ready as a development prototype, while the final assignment release remains open because the full 73-piece class catalog is unfinished and the application still needs the owner's manual runtime check. This is an additive progress note; earlier README records remain intact.

### 2026-11-26: Assignment extetromino catalog

Added [`game_extetrominoes.py`](game_extetrominoes.py) with 73 named `Shape` subclasses. Each class generates occupied cells in its geometry method, and the shared base exposes orientation profiles containing the shape, bounding box, and potential holes. JSON configuration now accepts `extetromino_1` through `extetromino_73`; the example variant uses these class-based entries. The starter source contains 74 rows, but its default selector exposes IDs 1–73, so row 74 is excluded pending clarification. This addendum supersedes the earlier Step 10 note that the 73-piece catalog was missing; Step 10 still needs the owner's runtime/manual check. The source archive needs rebuilding to include this update.

### 2026-11-26: Catalog source package refresh

Rebuilt `dist/ExTetris-prototype-source.zip` with the class catalog and updated docs/report. Its 24-member listing and ZIP integrity were checked. This confirms packaging, not gameplay behavior; runtime/manual verification remains outstanding.

### 2026-11-26: Manual package smoke-check instructions

Added package extraction, environment setup, launch, configuration, and gameplay checklist instructions to [`docs/RELEASE_REVIEW.md`](docs/RELEASE_REVIEW.md). These are directions for the owner to run; no app launch or gameplay test was performed here. The package archive is being refreshed to include this documentation update.

### 2026-11-26: Example piece distribution

The original example JSON had only two positive piece weights and explicitly disabled the third entry, so only two IDs could appear. Replaced its piece set with all 73 selectable `extetromino_N` entries at equal positive weight. The manual now distinguishes its short weighting examples from the full shipped example config. The archive needs another refresh to include this correction.

### 2026-11-26: Full-piece example package

Refreshed the example archive with all 73 IDs enabled at equal weight. The JSON contains 73 positive-weight entries, and the rebuilt archive passes its ZIP integrity check. Re-extract the archive before trying the updated sample.

### 2026-11-26: Submission requirements from the assignment PDF

The PDF requires a bundle containing source and/or binaries, build/run scripts or a makefile, design documentation with graphics/UML, API documentation, an AI usage report, and a Game Programmer's Manual that enables a programmer without programming expertise to design and release a variant. It does not specify the upload platform or archive format. Its stated deadline, 21 October, conflicts with the PDF's November 2026 date; confirm the current deadline and submission channel with the course staff. See [`docs/RELEASE_REVIEW.md`](docs/RELEASE_REVIEW.md) for the current package review; manual runtime verification remains outstanding.

### 2026-11-26: Owner confirms package runs

The owner reports that the application is running fine. The `dist` source ZIP is the practical package to submit through the course's confirmed submission channel. The PDF still does not specify that channel or a required archive format.

### 2026-11-26: Continued development and final reports

Added [`docs/CONTINUED_DEVELOPMENT_REPORT.md`](docs/CONTINUED_DEVELOPMENT_REPORT.md) as the primary narrative of design evolution, earlier unsuccessful attempts, corrections, results, and trade-offs. Added [`docs/FINAL_REPORT.md`](docs/FINAL_REPORT.md) as a concise outcome summary. The existing verbatim AI transcript remains in [`AI_USAGE_REPORT.md`](AI_USAGE_REPORT.md). The reports distinguish the owner's runtime confirmation from archive-integrity checks and avoid inventing effort hours.

Added a designer/player use-case diagram and extension-responsibility explanation to [`docs/DESIGN.md`](docs/DESIGN.md). Added current-state addenda to the design, manual, and release review so older checkpoint notes remain visible but are not mistaken for the latest status.

This latest owner report that the application runs fine supersedes earlier progress entries saying manual runtime verification was still outstanding. Those entries are preserved as historical checkpoints. The archive was refreshed to include both reports and the current documentation; its 26 files pass ZIP integrity checking.

### 2026-11-26: Remove unused starter modules

Removed the standalone starter `engine.py`, `board.py`, and `shape.py` because no current game module, launcher, or packaging logic depends on them. Earlier README entries above are retained as historical records. Kept `allextetrominoes.py`, which is still imported by the new engine's compatibility factory and the legacy shape-catalog adapter. The package list and API reference were updated accordingly.
