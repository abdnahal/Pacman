# Acceptance tests

Baseline: current working tree after the docstring/parser review. This document
separates repeatable committed tests from exploratory headless checks and manual
work still required. It is not a claim that the complete evaluation has passed.

## Repeatable automated checks

```bash
make lint
uv run python -m unittest discover -s tests -v
```

| Check | Observed result | Evidence |
|---|---|---|
| flake8 and mypy | Pass | Required Makefile flags; 14 Python files checked |
| Parser regression suite | 22 tests pass | `tests/test_config.py`, with additional subcases |
| Docstring coverage | Pass | AST inspection: 124 class/function/method definitions, none missing |
| Wrong/missing CLI arguments | Pass | Explicit `pac-man.py` script prints usage and returns exit code 2 |
| Makefile launch commands | Corrected by inspection | Run/debug now target `pac-man.py config.json`; fresh-install execution pending |
| Module and console launch | Fail | Missing `pacman.__main__` and `pacman.main`; module invocation is not advertised as supported |

Parser coverage: valid values, default keys, missing files, hash/slash comments,
quoted comment markers and escapes, malformed JSON, invalid roots, unknown keys,
integer type/range handling, cheat booleans, filenames, level shapes, inherited
seeds, count limits, unchanged defaults, extensions, read failures, and encoding.

## Exploratory checks already performed

Using Pygame dummy video/audio drivers and temporary score files, the review
exercised menu/HUD rendering, level/spawn creation, item scoring, ghost eating and
respawn, loss of a life, pause routing, cheats F1–F6, level transitions, win/loss
screens, and reload of an ordinary saved highscore. These were successful smoke
checks, not a full manual playthrough or a committed gameplay regression suite.

The same review reproduced B02–B05: skipped intermediate pellets, collection on
mid-cell reversal, invalid score-file encoding, and silent save failure.
See [the repair guide](repair_guide.md) for reproduction and regression targets.

## Required manual/clean-environment checks

| Scenario | Expected result | Status |
|---|---|---|
| Fresh clone and `make install`, `make run`, `make debug` | Correct environment and one-config CLI | Pending; Makefile commands now corrected |
| Maze generator replaced with assigned package | Game continues using unmodified external generator | Pending |
| Full playthrough without level-skip cheat | Collect every item, keep lives/score, finish all levels | Pending |
| Restart first level, then start later levels | First maze repeats; later mazes randomize | Pending implementation |
| Normal and frightened ghosts | All chase normally and flee temporarily | Manual verification pending; GreedyGhost concern |
| Pause for several seconds | No timer, movement, or respawn advancement | Manual timing check pending |
| Window resizing at multiple level sizes | Maze/HUD/text remain readable and aligned | Pending |
| Failed score write and invalid score encoding | Clear failure handling; no premature termination | Currently fails |
| Win and loss with valid/invalid/blank names | Top-ten persistence and correct return flow | Basic smoke pass; manual full cycle pending |
| Regenerate standalone build and install elsewhere | Assets/config available without development checkout | Pending |
| Download game from gaming platform | Usable published/private build and instructions | Not demonstrated |

For future runs, record the date, environment, commit, tester, expected result,
actual result, and any blocker IDs. Use temporary files for destructive/corrupt
score tests instead of a player's real score file.
