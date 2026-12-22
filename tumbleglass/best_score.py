"""Keeps the best score in a small text file next to the code."""

from pathlib import Path

BEST_SCORE_FILE = Path(__file__).parent / "best_score.txt"


def load_best_score(path=BEST_SCORE_FILE):
    try:
        return int(path.read_text())
    except (FileNotFoundError, ValueError):
        return 0  # never saved, or the file doesn't hold a number


def save_best_score(score, path=BEST_SCORE_FILE):
    path.write_text(str(score))
