"""Create a source archive for the current ExTetris prototype."""

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


PROJECT_ROOT = Path(__file__).resolve().parent
ARCHIVE_PATH = PROJECT_ROOT / "dist" / "ExTetris-prototype-source.zip"
FILES = (
    "README.md",
    "AI_USAGE_REPORT.md",
    "requirements.txt",
    "Makefile",
    "run_game.sh",
    "package_source.py",
    "game_config.example.json",
    "game_config.py",
    "game_extetrominoes.py",
    "game_view.py",
    "game_engine.py",
    "game_board.py",
    "game_shape.py",
    "game_shape_catalog.py",
    "game_piece_selection.py",
    "allextetrominoes.py",
    "docs/README.md",
    "docs/DESIGN.md",
    "docs/API.md",
    "docs/GAME_PROGRAMMER_MANUAL.md",
    "docs/RELEASE_REVIEW.md",
    "docs/CONTINUED_DEVELOPMENT_REPORT.md",
    "docs/FINAL_REPORT.md",
)


def main() -> None:
    missing = [name for name in FILES if not (PROJECT_ROOT / name).is_file()]
    if missing:
        raise FileNotFoundError("Missing release files: " + ", ".join(missing))

    ARCHIVE_PATH.parent.mkdir(parents=True, exist_ok=True)
    if ARCHIVE_PATH.exists():
        ARCHIVE_PATH.unlink()

    with ZipFile(ARCHIVE_PATH, "w", compression=ZIP_DEFLATED) as archive:
        for name in FILES:
            archive.write(PROJECT_ROOT / name, arcname=f"ExTetris/{name}")

    print(f"Created {ARCHIVE_PATH}")


if __name__ == "__main__":
    main()
