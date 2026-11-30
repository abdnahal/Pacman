import json
import re
from pathlib import Path
from typing import TypedDict, TypeGuard


class HighScoreEntry(TypedDict):
    """Store a validated player name and non-negative score."""
    name: str
    score: int


class HighScoreStore:
    """Read and write the ten highest scores in a JSON file."""
    def __init__(self, filename: str) -> None:
        """Remember the score file path without opening or creating it."""
        self.path = Path(filename)

    def load(self) -> list[HighScoreEntry]:
        """Return up to ten valid scores, sorted from highest to lowest.

        Treat missing, unreadable, or malformed JSON files as empty.
        """
        if not self.path.is_file():
            return []
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            if not isinstance(data, list):
                return []
            scores: list[HighScoreEntry] = []
            for item in data:
                if not isinstance(item, dict):
                    continue
                name = item.get("name")
                score = item.get("score")
                if self.valid_name(name) and isinstance(
                                score, int) and not isinstance(score, bool):
                    if score >= 0:
                        scores.append({"name": name.strip()[:10],
                                       "score": score})
            scores.sort(key=lambda item: item["score"], reverse=True)
            return scores[:10]
        except (OSError, json.JSONDecodeError, UnicodeDecodeError):
            return []

    @staticmethod
    def valid_name(name: object) -> TypeGuard[str]:
        """Accept one to ten ASCII letters, digits, or spaces."""
        return (
            isinstance(name, str)
            and 0 < len(name) <= 10
            and re.fullmatch(r"[A-Za-z0-9 ]+", name) is not None
        )

    def add(self, name: str, score: int) -> bool:
        """Save a validated score and return whether writing succeeded.

        Trim the name and retain only the ten highest entries.
        """
        name = name.strip()
        if not self.valid_name(name):
            return False
        if not isinstance(score, int) or isinstance(score, bool) or score < 0:
            return False
        scores = self.load()
        scores.append({"name": name[:10], "score": score})
        scores.sort(key=lambda item: item["score"], reverse=True)
        scores = scores[:10]
        try:
            self.path.write_text(json.dumps(scores, indent=2),
                                 encoding="utf-8")
            return True
        except OSError:
            return False
