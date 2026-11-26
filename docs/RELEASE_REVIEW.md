# Package and Release Review

## Current-state addendum (2026-11-26)

Earlier review notes below are retained as historical checkpoints and contain statuses that were true before the 73-piece catalog, full example distribution, expanded report set, and owner runtime confirmation. Current deliverables are listed in `FINAL_REPORT.md`; development evolution and evidence are in `CONTINUED_DEVELOPMENT_REPORT.md`. The owner reports the app is running fine. The source archive currently includes 23 files and has passed ZIP integrity checking. The unused starter `engine.py`, `board.py`, and `shape.py` are no longer included; `allextetrominoes.py` remains for compatibility. Course staff must confirm the actual submission channel and deadline because the PDF does not state the channel and its printed date/deadline appear inconsistent.

## Package contents

`dist/ExTetris-prototype-source.zip` is a source package, not a compiled binary. It contains the new engine, board, shape, selection, config, and view modules; the starter reference modules; the example JSON; dependency and launch files; the README and AI-use report; and the design/API/manual documents.

The archive is generated from the explicit file list in `package_source.py`, so local virtual environments, caches, and unrelated files are not included.

## Rebuild and launch

From the extracted `ExTetris` directory:

```sh
make install
cp game_config.example.json my_variant.json
# Edit my_variant.json in a text editor.
make run CONFIG=my_variant.json
```

To make a fresh source archive from the project folder:

```sh
make package
```

On macOS, `make run PYTHON=/path/to/python3 CONFIG=my_variant.json` can select a Python installation with working Tk support. NumPy is installed from `requirements.txt`; Tkinter is supplied by the Python distribution or operating system.

## Review record

- The source archive was generated and its member listing was inspected. It contains 23 explicitly listed project files.
- The documentation commands and configuration example were cross-checked against the current file names and APIs.
- The application was not launched during this review, and no code tests were run, consistent with the project owner's preference to test manually.

## Readiness

This is a packaged development prototype, not a final assignment release. The JSON loader currently supports four shape families; the assignment's full 73-piece class catalog is not implemented. The owner should also launch the packaged view and complete manual gameplay checks before relying on the package. Step 10 remains open until those scope and runtime checks are satisfied.

## Catalog expansion update (2026-11-26)

The 73 selectable starter entries have since been added as named shape subclasses and exposed to JSON configuration. The archive must be rebuilt to include that module and the updated example/docs. The remaining release check is the owner's runtime/manual verification; the 74th stored starter row remains an unresolved source discrepancy.

The archive was then rebuilt with the catalog and updated report/docs. It contains 24 files, and its ZIP integrity check passed. This confirms the source package structure, not gameplay behavior.

## Manual package check

Extract and test a separate copy so the working project files are not involved:

```sh
mkdir -p /tmp/extetris-package-check
unzip -o /Users/riddhimaandwivedi/Developer/Tetris/dist/ExTetris-prototype-source.zip -d /tmp/extetris-package-check
cd /tmp/extetris-package-check/ExTetris
python3 -m venv .venv
source .venv/bin/activate
make install
python -c 'import tkinter, numpy; print("Tkinter and NumPy import successfully")'
make run CONFIG=game_config.example.json
```

If the selected `python3` has no Tkinter, use a Python installation that includes Tk support. For the existing project environment, run `make run PYTHON=/Users/riddhimaandwivedi/Developer/Tetris/.venv-modern/bin/python CONFIG=game_config.example.json` from the extracted directory instead.

In the window, check that pieces descend while moving left/right repeatedly; controls rotate and move pieces; soft drop and hard drop work; a blocked piece locks; rows clear and score changes; pause freezes/resumes; New Game resets; and a blocked spawn ends the game. Then copy the example config, change the board or piece weights/types, and launch with `make run CONFIG=my_variant.json`.

There is no automated test suite or `make test` target. The commands above are a user-run smoke check, not a test result recorded by Codex.

## Example distribution correction (2026-11-26)

The shipped example config now enables all 73 selectable piece IDs at equal weight. The source archive was regenerated with this configuration and the updated report; inspection confirmed 73 enabled entries and a valid ZIP archive. An already extracted package copy must be replaced to get this change.
