# utils.py
import os

ROOT = os.path.dirname(__file__)
HIGHSCORE_FILE = os.path.join(ROOT, "highscore.txt")

def load_highscore() -> int:
    try:
        with open(HIGHSCORE_FILE, "r", encoding="utf-8") as f:
            value = f.read().strip()
            return int(value) if value else 0
    except (FileNotFoundError, ValueError):
        return 0

def save_highscore(value: int) -> None:
    with open(HIGHSCORE_FILE, "w", encoding="utf-8") as f:
        f.write(str(int(value)))
