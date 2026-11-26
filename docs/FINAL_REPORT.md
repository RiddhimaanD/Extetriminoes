# ExTetris Final Project Report

## Project summary

ExTetris is a Python Tetris-like game engine with a Tkinter view and JSON-based variant configuration. The design separates the game rules from drawing and input, represents pieces through classes, and selects pieces through configurable relative weights.

This report summarizes the delivered state. The more detailed account of design changes, unsuccessful attempts, corrections, and evidence is in [Continued Development Report](CONTINUED_DEVELOPMENT_REPORT.md); the turn-by-turn AI prompt/response record is in [AI Usage Report](../AI_USAGE_REPORT.md).

## Assignment goals addressed

| Goal | Project response |
| --- | --- |
| Separate engine behavior from a specific view | `GameEngine` holds gameplay state/rules; `TkGameView` draws, handles keys, and schedules gravity. |
| Board and game behavior | Board collision/placement, movement, rotations, drops, locking, row clearing, score, pause/reset, and game-over handling are represented in the engine/board APIs. |
| Class-based shape design | `Shape` provides orientation-aware geometry; `game_extetrominoes.py` defines named classes for selectable IDs 1–73. Matrices are derived for board interoperability rather than being the piece-definition input. |
| Shape and landing-hole properties | Shape geometry exposes occupied cells, bounding boxes, and potential holes by orientation. The project's hole formula is explicitly an interpretation because the assignment does not provide one. |
| Configurable piece distribution | `WeightedRandomSelectionStrategy` uses named relative weights; zero disables a piece and omitted entries exclude it. |
| Designer configuration | Versioned JSON controls board size, spawn, gravity interval, score, controls, piece IDs, and weights. The sample enables all 73 selectable IDs equally. |
| Documentation and delivery | Design/UML, API, Game Programmer's Manual, release review, AI report, build/run helpers, and source archive are included. |

## Architecture

`GameConfig` loads/validates JSON and builds the board, catalog, strategy, and engine. `GameEngine` coordinates a `Board`, an active `Shape`, and the piece-selection strategy. The catalog maps names to fresh shape factories. `TkGameView` converts configured key actions to engine methods and uses a timer to call gravity ticks.

See [Design Overview](DESIGN.md) for the class diagram and design decisions, and [API Reference](API.md) for method and configuration details.

## Variant workflow

A designer copies `game_config.example.json`, edits supported values and piece weights, and launches with `make run CONFIG=my_variant.json` (or the Python command in the manual). The Game Programmer's Manual documents the fields, controls, baseline rules, installation, and launch process. This is a text configuration workflow; it does not include a graphical editor.

## Verification and results

The owner reports that the application is running fine. The package archive has had its ZIP integrity checked and its contents inspected. Earlier development also documented the blank Tk 8.5 window and Tk 9.1/dialog compatibility correction. No automated test suite, complete test matrix, or independent end-to-end runtime verification is claimed. See [Release Review](RELEASE_REVIEW.md) and the development report for evidence boundaries.

The starter example initially enabled only two IDs; after the owner observed only two piece types, the example was updated to enable all 73 selectable IDs at equal weight. Because the catalog contains repeated geometries, the number of visibly unique forms may be lower than 73.

## Limitations and decisions

- The course must confirm the deadline and upload location. The local PDF does not prescribe a submission platform or archive format and contains a deadline/date mismatch.
- The hole formula is a documented design choice, not specified by the assignment.
- The 74th starter row is not in the default selectable range and is not included in the 73-class catalog.
- The unneeded starter UI/board/shape modules were removed from the current package; `allextetrominoes.py` remains for compatibility paths.
- JSON must be edited with valid syntax; there is no graphical variant editor.
- The package is source code and launch/build helpers, not a standalone binary.
- No measured effort hours exist for the AI/no-AI comparison; see the qualitative analysis in the continued-development report.

## Deliverables

- Source and example configuration: project modules and `game_config.example.json`.
- Build/run support: `Makefile`, `run_game.sh`, `requirements.txt`, and `package_source.py`.
- Documentation: [Design Overview](DESIGN.md), [API Reference](API.md), [Game Programmer's Manual](GAME_PROGRAMMER_MANUAL.md), [Release Review](RELEASE_REVIEW.md), [Continued Development Report](CONTINUED_DEVELOPMENT_REPORT.md), and [AI Usage Report](../AI_USAGE_REPORT.md).
- Source bundle: `dist/ExTetris-prototype-source.zip`.

