"""Exercise configuration parsing with valid and adversarial inputs."""

import copy
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from pacman.config import DEFAULTS, GameConfig, load_config


class ConfigTests(unittest.TestCase):
    """Check parser behavior without changing the project's config file."""

    def setUp(self) -> None:
        """Create an isolated directory for each test's input files."""
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / "config.json"

    def parse(self, text: str) -> tuple[GameConfig, list[str]]:
        """Write JSON text and return the parser's values and warnings."""
        self.path.write_text(text, encoding="utf-8")
        with redirect_stdout(io.StringIO()):
            return load_config(str(self.path))

    def parse_data(self, data: object) -> tuple[GameConfig, list[str]]:
        """Serialize a JSON-compatible value before parsing it."""
        return self.parse(json.dumps(data))

    def test_valid_configuration(self) -> None:
        """Preserve valid explicit settings, including zero-valued scores."""
        expected = copy.deepcopy(DEFAULTS)
        expected.update({
            "lives": 5, "pacgum": 0, "points_per_ghost": 0,
            "cheat_mode": True,
            "levels": [{"width": 12, "height": 10, "seed": 7}],
        })
        actual, warnings = self.parse_data(expected)
        self.assertEqual(actual, expected)
        self.assertEqual(warnings, [])

    def test_missing_keys_use_defaults(self) -> None:
        """Fill every absent setting from documented defaults."""
        actual, warnings = self.parse_data({})
        self.assertEqual(actual, DEFAULTS)
        self.assertTrue(any("Missing configuration keys" in warning
                            for warning in warnings))

    def test_missing_file(self) -> None:
        """Use defaults and explain a missing JSON configuration file."""
        with redirect_stdout(io.StringIO()):
            actual, warnings = load_config(str(self.path))
        self.assertEqual(actual, DEFAULTS)
        self.assertTrue(any("not found" in warning for warning in warnings))

    def test_hash_comments(self) -> None:
        """Accept full-line and trailing hash comments outside strings."""
        actual, _ = self.parse(
            '# heading\n{\n  "lives": 4, # lives\n'
            '  "seed": 7\n}\n'
        )
        self.assertEqual(actual["lives"], 4)
        self.assertEqual(actual["seed"], 7)

    def test_slash_comments(self) -> None:
        """Accept slash comments without requiring preceding whitespace."""
        actual, _ = self.parse(
            '// heading\n{\n"lives": 4,// lives\n"seed": 7\n}'
        )
        self.assertEqual(actual["lives"], 4)
        self.assertEqual(actual["seed"], 7)

    def test_comment_markers_inside_strings(self) -> None:
        """Preserve hashes, slashes, escaped quotes, and backslashes."""
        for name in (
            "scores#final.json", "scores // final.json",
            'scores " // final.json', 'scores \\" # final.json',
        ):
            with self.subTest(name=name):
                actual, _ = self.parse_data({"highscore_filename": name})
                self.assertEqual(actual["highscore_filename"], name)

    def test_malformed_json(self) -> None:
        """Fall back safely for empty, truncated, or invalid JSON."""
        for text in ("", "{", '{"lives": 4,}', "# comment only"):
            with self.subTest(text=text):
                actual, warnings = self.parse(text)
                self.assertEqual(actual, DEFAULTS)
                self.assertTrue(warnings)

    def test_invalid_root(self) -> None:
        """Reject valid JSON values that are not configuration objects."""
        root: object
        for root in (None, [], 12, "text", True):
            with self.subTest(root=root):
                actual, warnings = self.parse_data(root)
                self.assertEqual(actual, DEFAULTS)
                self.assertTrue(warnings)

    def test_unknown_keys_are_ignored(self) -> None:
        """Ignore extra top-level and per-level fields."""
        actual, _ = self.parse_data({
            "unknown": {"anything": [1, 2]},
            "levels": [{"width": 12, "height": 10, "extra": True}],
        })
        self.assertNotIn("unknown", actual)
        self.assertNotIn("extra", actual["levels"][0])

    def test_integer_settings(self) -> None:
        """Default invalid types and clamp every bounded integer setting."""
        bounds = {
            "lives": (1, 99), "pacgum": (0, 10000),
            "points_per_pacgum": (0, 100000),
            "points_per_super_pacgum": (0, 100000),
            "points_per_ghost": (0, 100000),
            "seed": (0, 2147483647), "level_max_time": (1, 86400),
        }
        defaults = dict(DEFAULTS)
        value: object
        for key, (minimum, maximum) in bounds.items():
            for value in (None, True, False, "3", 2.5, [], {}):
                with self.subTest(key=key, value=value):
                    actual, warnings = self.parse_data({key: value})
                    self.assertEqual(dict(actual)[key], defaults[key])
                    self.assertTrue(warnings)
            for value, expected in (
                (minimum - 1, minimum), (maximum + 1, maximum),
                (minimum, minimum), (maximum, maximum),
            ):
                with self.subTest(key=key, value=value):
                    actual, _ = self.parse_data({key: value})
                    self.assertEqual(dict(actual)[key], expected)

    def test_cheat_boolean(self) -> None:
        """Accept only actual booleans for cheat mode."""
        value: object
        for value in (0, 1, "true", None, [], {}):
            with self.subTest(value=value):
                actual, warnings = self.parse_data({"cheat_mode": value})
                self.assertIs(actual["cheat_mode"], False)
                self.assertTrue(warnings)
        for value in (True, False):
            actual, _ = self.parse_data({"cheat_mode": value})
            self.assertIs(actual["cheat_mode"], value)

    def test_highscore_filename(self) -> None:
        """Trim valid filenames and default blank or non-string values."""
        value: object
        for value in (None, "", "   ", 7, [], {}):
            with self.subTest(value=value):
                actual, warnings = self.parse_data({
                    "highscore_filename": value,
                })
                self.assertEqual(actual["highscore_filename"],
                                 DEFAULTS["highscore_filename"])
                self.assertTrue(warnings)
        actual, _ = self.parse_data({"highscore_filename": " scores.json "})
        self.assertEqual(actual["highscore_filename"], "scores.json")

    def test_invalid_level_arrays(self) -> None:
        """Use one default level for missing or invalid level arrays."""
        value: object
        for value in (None, [], {}, "levels", True):
            with self.subTest(value=value):
                actual, warnings = self.parse_data({"levels": value})
                self.assertEqual(actual["levels"], DEFAULTS["levels"])
                self.assertTrue(warnings)

    def test_invalid_level_entries(self) -> None:
        """Replace invalid level entries and clamp dimensions and seeds."""
        actual, warnings = self.parse_data({
            "seed": 123,
            "levels": [None, {"width": 1, "height": 999, "seed": -1}],
        })
        self.assertEqual(actual["levels"], [
            {"width": 25, "height": 15, "seed": 123},
            {"width": 10, "height": 100, "seed": 0},
        ])
        self.assertTrue(warnings)

    def test_per_level_types(self) -> None:
        """Default invalid types in all three per-level integer fields."""
        value: object
        for value in (True, None, "12", 1.5, [], {}):
            with self.subTest(value=value):
                actual, warnings = self.parse_data({
                    "levels": [{"width": value, "height": value,
                                "seed": value}],
                })
                self.assertEqual(actual["levels"], DEFAULTS["levels"])
                self.assertTrue(warnings)

    def test_seed_inheritance(self) -> None:
        """Use the global seed only when a level omits its own seed."""
        actual, warnings = self.parse_data({
            "seed": 123, "levels": [{}, {"seed": 7}],
        })
        self.assertEqual([level["seed"] for level in actual["levels"]],
                         [123, 7])
        self.assertTrue(any("level 1: missing" in warning
                            for warning in warnings))

    def test_level_count_limit(self) -> None:
        """Bound configuration processing to twenty level entries."""
        actual, warnings = self.parse_data({
            "levels": [{} for _ in range(25)],
        })
        self.assertEqual(len(actual["levels"]), 20)
        self.assertTrue(any("keeping the first 20" in warning
                            for warning in warnings))

    def test_defaults_are_not_mutated(self) -> None:
        """Keep later parser calls independent of returned mutable levels."""
        original = copy.deepcopy(DEFAULTS)
        actual, _ = self.parse_data({})
        actual["levels"][0]["width"] = 99
        another, _ = self.parse_data({})
        self.assertEqual(DEFAULTS, original)
        self.assertEqual(another, original)

    def test_wrong_extension(self) -> None:
        """Reject a non-JSON filename whether or not it exists."""
        filename = self.path.with_suffix(".txt")
        with redirect_stdout(io.StringIO()):
            with self.assertRaisesRegex(ValueError, "extension"):
                load_config(str(filename))
            filename.write_text("{}")
            with self.assertRaisesRegex(ValueError, "extension"):
                load_config(str(filename))

    def test_uppercase_extension(self) -> None:
        """Accept a JSON extension regardless of letter case."""
        self.path = self.path.with_suffix(".JSON")
        actual, _ = self.parse_data({})
        self.assertEqual(actual, DEFAULTS)

    def test_read_failure(self) -> None:
        """Return defaults and a warning when reading the file fails."""
        self.path.write_text("{}")
        with patch.object(Path, "read_text", side_effect=PermissionError(
                13, "Permission denied")), redirect_stdout(io.StringIO()):
            actual, warnings = load_config(str(self.path))
        self.assertEqual(actual, DEFAULTS)
        self.assertTrue(any("Could not read" in item for item in warnings))

    def test_invalid_encoding(self) -> None:
        """Handle invalid UTF-8 without terminating configuration loading."""
        self.path.write_bytes(b"\xff\xfe\x80")
        with redirect_stdout(io.StringIO()):
            actual, warnings = load_config(str(self.path))
        self.assertEqual(actual, DEFAULTS)
        self.assertTrue(warnings)


if __name__ == "__main__":
    unittest.main()
