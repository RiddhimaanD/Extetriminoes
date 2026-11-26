# Continued Development Report

## Purpose and priority

This report makes the development process reviewable. It records how the design and implementation changed, including unsuccessful approaches and corrections. The source ZIP is supporting evidence; the development record is the primary account of the work, as emphasized in the submission guidance supplied by the project owner.

## Requirements and source distinction

The local assignment PDF asks for an extensible Tetris-like engine and, at minimum, design materials (including diagrams), an API or application programmer's manual, and an AI usage report. It also calls for a class hierarchy that avoids initializing the assignment pieces as matrices/raw data and for shape, bounding-box, and landing-hole treatment across orientations.

The project owner additionally supplied course submission guidance emphasizing the continued development report, preservation of all attempts, design evolution, implementation details, results, modifications/research, trade-offs, and comparison of effort with and without AI assistance. That pasted guidance is recorded as owner-supplied submission context, distinct from the PDF text.

## Development timeline and evolution

### 1. Starter implementation and environment investigation

The starter program was copied into separate reference files (`engine.py`, `board.py`, `shape.py`, and `allextetrominoes.py`). The first manual run accepted a piece count and entered Tk, but the visible window was blank. An initial source-level color/contrast change did not address the cause. A standalone Tk label was also blank under the existing Python 3.9/Tk 8.5 environment. A separate Homebrew Python 3.13/Tk 9.1 environment rendered Tk widgets, identifying the runtime combination as the problem rather than missing board text.

A later attempt exposed a separate Tk 9.1 incompatibility: the starter's `simpledialog.Dialog` called the unavailable `::tk::unsupported::MacWindowStyle` command at game over. Removing that dialog path and presenting game-over/about information in the board view addressed the reported error. These attempts were retained in the conversation transcript and README rather than hidden as throwaway work.

### 2. New engine design, explored in pieces

The implementation was separated from the starter rather than replacing it. `GameEngine`, `Board`, `Shape`, `ShapeCatalog`, and `PieceSelectionStrategy` were designed as distinct responsibilities. At first, generic coordinate and legacy-matrix adapters helped explore wiring and compatibility. The design then moved toward class-generated geometry for the assignment catalog. The original starter modules remain in the project as references.

The new engine owns game rules and state; a Tk view handles rendering, input, and timer callbacks. The shape base derives occupied cells, orientation, bounding boxes, matrices for board interoperability, and potential holes. The assignment does not give a hole formula; this project documents its own column-shadow interpretation, so that choice should be presented as a design interpretation rather than an instructor-defined rule.

### 3. Distribution policy and designer configuration

The starter's repeated-ID list was replaced on the new path with a named catalog and weighted selection strategy. JSON configuration exposes board dimensions, spawn, gravity interval, row score, controls, selected pieces, and relative weights. This makes a variant editable without editing engine source, though it still requires editing valid JSON in a text editor and is not a graphical no-code editor.

### 4. Catalog and observed distribution issue

A first sample config had only two positive piece weights (a third entry was disabled), so the game could show only two selected piece IDs. After the owner reported seeing two shapes, the sample configuration was corrected to include all 73 selectable extetromino IDs at equal positive weight. Some IDs in the source catalog may have duplicate geometry, so 73 IDs do not necessarily mean 73 visually unique silhouettes. The starter source has 74 stored rows, while its default selectable range uses IDs 1–73; ID 74 remains excluded pending clarification.

### 5. Gravity/input behavior

Repeated left/right or rotation keypresses were restarting the full gravity wait, allowing descent to be postponed indefinitely. The Tk view was changed so ordinary movement and rotation do not reset the already scheduled gravity deadline. Pause, restart, and hard drop still synchronize the timer as documented.

### 6. Documentation and packaging

The project added design/UML, API, Game Programmer's Manual, release review, README progress entries, and this continued-development report. A source ZIP is generated from an explicit file list and includes source, configuration, scripts, and reports. The user's latest message confirms that the application runs successfully in their environment. This is owner-reported manual verification; no independent gameplay test suite or exhaustive case-by-case results are claimed here.

## Current architecture and delivered work

- UI-independent game logic in `game_engine.py` and `game_board.py`.
- Shape abstraction and named extetromino subclasses in `game_shape.py` and `game_extetrominoes.py`.
- Named factories and weighted selection in `game_shape_catalog.py` and `game_piece_selection.py`.
- JSON-to-runtime configuration in `game_config.py` and `game_config.example.json`.
- Tkinter view in `game_view.py`.
- Starter source retained as reference.
- `Makefile`, `run_game.sh`, `requirements.txt`, and `package_source.py` for setup, launch, and source packaging.
- Design, API, Game Programmer's Manual, release review, AI usage transcript, and this report.

## Results and evidence

The project is launchable according to the owner's confirmation. The conversation also records prior direct observations for the starter environment issue: Tk 8.5 produced a blank widget, Tk 9.1 displayed it, and the modified starter displayed under Tk 9.1. Archive structure/integrity checks were performed and reported in the AI usage report. These are different evidence types: archive integrity is an automated packaging check; successful gameplay is currently the owner's manual report.

The AI usage transcript is `AI_USAGE_REPORT.md`. It contains the conversation turns captured in this project context, verbatim user prompts and user-facing assistant responses, and work-log interpretations. It should be reviewed before submission to ensure it matches any course expectation for completeness and includes the student's own assessment of effort and learning.

## Limitations and open points

- The course submission channel and final deadline have not been established by the local assignment PDF; it says “Submit by 21 Oct” while being dated November 2026. Confirm course logistics separately.
- The PDF does not state the exact hole-classification formula; the current formula is a documented project choice.
- The catalog follows the 73 selectable IDs; the extra stored row 74 is unresolved.
- The configuration is JSON-based; users need to edit JSON carefully. There is no graphical configuration editor.
- The source is a Python source package rather than a compiled binary.
- No automated test suite or independently observed full gameplay test run is recorded. The owner says the application is running fine.
- The AI report's effort comparison is qualitative because no measured hours for either scenario were collected. The report should not invent time savings or claim unobserved learning outcomes.

## Effort comparison: AI-assisted and AI-unavailable scenarios

This is a reasoned comparison, not a time study. With AI assistance, the work was divided into small design discussions, implementation drafts, documentation, and packaging steps. AI reduced the amount of boilerplate and made it easier to iterate on architecture and explanations. The project owner still supplied requirements, selected design directions, ran the application, diagnosed observed behavior with assistance, identified the two-shape issue, and confirmed the final runtime behavior.

Without AI assistance, the same work would require the student to inspect the starter and assignment, design and implement the engine/catalog/config/view interfaces, debug the macOS Python/Tk environment and dialog incompatibility, create all piece definitions, write the manuals/report, and package the release independently. That would likely require substantially more independent coding and documentation time, but there are no measured hours to quantify the difference. AI also introduced risks visible in the record: early docs/status became stale as implementation evolved, initial display styling did not fix the Tk environment, and the first example distribution exposed only two positive-weight IDs. Review and correction were still necessary.

## Submission review checklist

- [ ] Confirm submission channel and deadline with the course staff.
- [ ] Review the full conversation transcript and add any missing exchanges or personal reflections required by the course.
- [ ] Confirm the final ZIP contains the current reports and source.
- [ ] Include the source package and report documents using the submission method specified by the course.

## Starter module pruning update (2026-11-26)

The standalone starter files `engine.py`, `board.py`, and `shape.py` were removed after confirming no current `game_*.py`, launch, or packaging code depends on them. Their earlier use, environment debugging, and removal are retained in this report and the AI transcript. `allextetrominoes.py` remains because `game_engine.py` uses its default compatibility factory and `game_shape_catalog.py` exposes a legacy adapter; removing it would require removing those compatibility APIs too, which was outside this narrow cleanup.

