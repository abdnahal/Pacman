*This project has been created as part of the 42 curriculum by abdnahal, mberouak.*

# Pac-Man

## Description

A Python Pac-Man school project with generated mazes, buffered player movement,
normal and power pellets, autonomous ghosts, scoring, lives, timed levels,
pause/resume, persistent highscores, and evaluation cheats. Pygame provides the
window, drawing, input events, and audio. The assigned external A-Maze-ing wheel
provides maze generation.

The project is under development. The checked-in configuration currently has
three fixed-seed levels. The subject requires at least ten levels, with random
levels after the first. See [current progress](project_management/progress_tracking.md)
for the remaining evaluation requirements and known defects.

## Instructions

### Requirements and installation

The project metadata currently requires Python 3.13 or later. Run commands from
this repository's root so the example configuration and relative score path are
resolved consistently. Keep the supplied `images/`, `sounds/`, and generator wheel
available. A graphical session is required for normal play.

With `uv` installed:

```bash
make install
make run
```

Alternatively, use a Python 3.13+ virtual environment:

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip install mazegenerator-2.1.0-py3-none-any.whl
python pac-man.py config.json
```

The CLI accepts exactly one argument: a JSON configuration filename. For example,
inside the activated environment:

```bash
python3 pac-man.py config.json
```

Wrong argument counts print usage. Missing JSON files, malformed JSON, invalid
UTF-8, and invalid settings produce warnings and safe defaults; unsupported
filename extensions are rejected. No compilation step is required to run the
source.

`make run` launches the script with `config.json`; `make debug` launches the
same script through pdb. For another configuration, use the explicit script
command above. The installed `pacman` console command still points to a missing
function, and `python -m pacman` is unsupported because there is no `__main__.py`.
See [B01](project_management/blocking_points.md) for the remaining entry-point
work and clean-install verification.

### Quality checks and tests

```bash
make lint
uv run python -m unittest discover -s tests -v
```

`make lint` runs flake8 and mypy with the subject's required flags. The parser
suite has 22 tests covering defaults, comments, validation, file errors, and
preservation of default data. For a pip-installed environment, install `flake8`
and `mypy` separately and use the commands listed in the Makefile.

To debug the working script directly:

```bash
uv run python -m pdb pac-man.py config.json
```

`make clean` removes Python bytecode and tool caches. It does not remove assets or
saved scores.

### Controls and screens

- Arrow keys move Pac-Man; turns are buffered until the passage is open.
- Up/down arrows or W/S select menu options; Enter or Space confirms.
- Escape pauses gameplay. Escape in the pause menu resumes it.
- The pause menu also offers a return to the main menu.
- Highscores and instructions are accessible from the main menu; Escape returns.
- The HUD displays score, lives, current level, and remaining time.
- Running out of time or lives ends the run. Clearing both pellet sets advances
  to the next configured level; clearing the last level wins the run.
- The result screen accepts a name followed by Enter. An empty name skips saving.

## Configuration

`config.json` is JSON with `#` and `//` line comments. Comment markers inside
quoted strings are preserved. Unknown keys are ignored. Missing or invalid
values produce warnings; integer values are clamped to their allowed bounds.
Booleans are rejected where integers are expected.

| Key | Default | Accepted range / behavior |
|---|---|---|
| `highscore_filename` | `highscores.json` | Nonblank string; whitespace is trimmed |
| `lives` | 3 | 1–99 |
| `pacgum` | 42 | 0–10000; parsed but currently unused by pellet placement |
| `points_per_pacgum` | 10 | 0–100000 |
| `points_per_super_pacgum` | 50 | 0–100000 |
| `points_per_ghost` | 200 | 0–100000 |
| `seed` | 42 | 0–2147483647; inherited by levels that omit a seed |
| `level_max_time` | 90 | 1–86400 seconds per level |
| `cheat_mode` | false | Boolean |
| `levels` | One 25×15 level | Nonempty array; at most 20 entries retained |
| `levels[].width` | 25 | 10–100 cells |
| `levels[].height` | 15 | 10–100 cells |
| `levels[].seed` | Global `seed` | 0–2147483647 |

The supplied configuration has 12×10, 15×13, and 20×17 levels, all with seed 42,
and enables cheats. These example settings differ from the parser defaults.

Currently, normal pellets fill all cells reachable from the player's spawn,
except the four power-pellet positions. Changing `pacgum` does not change that
placement. Its intended behavior must be resolved before presenting it as an
active configuration option. All levels currently use their configured seed;
automatic random generation after level one remains outstanding.

## Highscore

`HighScoreStore` stores a JSON list of `{ "name": ..., "score": ... }` entries.
Names entered through the UI contain at most ten ASCII letters, digits, or spaces.
Scores are non-negative integers. Entries are sorted by descending score, and
only the top ten are retained.

A local JSON file fits this small game because it is readable, easy to inspect
at evaluation, and requires no database or online account. Relative filenames
are resolved from the working directory. The UI reads the board when displaying
highscores and saves a nonblank name from the result screen; a new run keeps the
existing file.

Missing files, ordinary read errors, malformed JSON, and invalid entries are
handled by ignoring unusable data. Two known gaps remain: invalid UTF-8 is not
caught by the score loader, and the name-entry handler ignores a failed save.
See [B04 and B05](project_management/blocking_points.md). Scores can therefore
be lost without a UI error until those fixes are applied.

## Maze Generation

`pacman/maze.py` adapts the supplied `mazegenerator.MazeGenerator` interface:

```python
MazeGenerator(size=(width, height), perfect=False, seed=seed)
```

The assigned wheel is used as-is. The game contains no replacement maze generator.
The adapter obtains the grid and entry/exit metadata, validates the dimensions,
and translates loading/generation failures into `MazeError`. Gameplay chooses its
own center and corner spawns rather than using the generator's entry and exit.

Each cell uses wall bits: up `1`, right `2`, down `4`, left `8`; `15` is fully
blocked. `Level.can_move()` checks both sides of a passage and the grid bounds.
Breadth-first search identifies cells reachable from the player. Ghost spawn
selection chooses distinct reachable positions near the corners, excluding the
player's position.

Compatibility must still be demonstrated after reinstalling the evaluator's
assigned generator package.

## Implementation

The loop processes events, advances active gameplay with elapsed time, and draws
the resulting state. Menus, gameplay, pause, instructions, highscores, and name
entry have separate states. Pause leaves input and drawing active while stopping
gameplay timers and movement.

The player uses integer grid coordinates plus fractional drawing coordinates.
Movement requests are buffered at intersections, and reversal is allowed between
cells. A normal move takes 0.22 seconds per cell. Ghost movement takes 0.30 seconds
per cell and consumes leftover elapsed time across successive moves.

Ordinary ghosts choose legal neighbors with the shortest BFS distance to the
player. `GreedyGhost` uses random movement with a preference for nearby cells;
it is not guaranteed to chase. Frightened ghosts choose neighbors with the
largest distance. Power pellets enable a six-second frightened period; eaten
ghosts return to their original spawn after two seconds. A damaging collision
resets actors and grants 1.5 seconds of player protection.

Collision checks compare fractional positions within a distance of 0.6 cells.
Pellets currently collect at the player's final grid reference once per update.
Known defects include missed pellets on multi-cell updates and early collection
on reversal; collision sampling can also miss crossings in long frames.

### Evaluation cheats

With `cheat_mode: true`:

| Key | Action |
|---|---|
| F1 | Toggle invincibility |
| F2 | Complete the current level; win after the final level |
| F3 | Freeze/unfreeze ghosts, including respawn timers |
| F4 | Add one life |
| F5 | Toggle double player speed |
| F6 | End the run with a loss |

Actions occur once per key press during gameplay. Toggles persist between levels
and reset on a new game. Frozen ghosts still collide. Invincibility does not stop
the level timer. Skipping a level does not award its uneaten pellets. Cheat-run
scores currently use the same highscore file.

### Assets and audio

The player and ghosts use cropped frames from the sprite sheets in `images/`.
Maze drawing is cached, and the completed canvas is scaled to fit the resizable
window. The HUD occupies a separate strip above the maze.

`background_music.ogg` is used outside gameplay and `ingame_music.ogg` during play.
Menu actions use `menu_move.wav` and `menu_select.wav`. The original `.mp3`-named
music assets were identified during development as WebM audio; the game loads
the Ogg versions. Record asset origins and redistribution permissions before
publishing a build; the repository does not yet provide that provenance.

## General Software Architecture

| Module | Responsibility |
|---|---|
| `pac-man.py` | Validate CLI usage and launch the application |
| `pacman/config.py` | Parse comments/JSON and return typed, validated settings |
| `pacman/maze.py` | Adapt the external generator and its failures |
| `pacman/types.py` | Shared positions, maze type, and direction/wall encoding |
| `pacman/level.py` | Maze legality, reachability, spawns, and pellet sets |
| `pacman/player.py` | Buffered input and continuous player movement |
| `pacman/ghost.py` | Ghost state, destination choice, movement, and respawn |
| `pacman/game.py` | Coordinate screens, input, score, timers, and progression |
| `pacman/display.py` | Load visual assets and render screens |
| `pacman/highscores.py` | Validate and persist score records |
| `pacman/pathfinding.py` | Reusable BFS distance-map function |
| `tests/test_config.py` | Configuration-parser regression tests |

`Game` owns the level, player, ghosts, display, and highscore store. Player and
ghost traversal share `Level.can_move()` through direct calls or `neighbors()`.
`GreedyGhost` inherits movement/respawn behavior from `Ghost`. Display reads the
objects' state to produce frames. `Game._player_distances()` currently duplicates
the BFS function in `pathfinding.py`; that module is not used by the active loop.

## Project Management

The confirmed responsibility split is:

- **abdnahal (Abdellatif Nahal):** gameplay and the remaining project work,
  including level logic, player/ghost behavior, scoring, persistence, integration,
  evaluation preparation, and documentation.
- **mberouak (Mohamed Berouak):** display/drawing and configuration parsing.

See the [management directory](project_management/README.md) for the timeline,
progress, technical decisions, risks, responsibilities, acceptance tests, and
blockers. The timeline is reconstructed from Git commits; it is not an original
schedule. Remaining work is explicitly marked as a proposed plan. The team must
review these documents and explain the implementation during evaluation.

## Resources

- [Pygame documentation](https://www.pygame.org/docs/): surfaces, rectangles,
  input events, fonts, display, and audio APIs.
- [Python JSON documentation](https://docs.python.org/3/library/json.html):
  JSON decoding, encoding, and errors.
- [Python unittest documentation](https://docs.python.org/3/library/unittest.html):
  regression tests, subtests, and temporary test fixtures.
- [mypy documentation](https://mypy.readthedocs.io/en/stable/): annotations,
  optional values, and typed dictionaries.
- [flake8 documentation](https://flake8.pycqa.org/en/latest/): style and source
  checks used by the required lint target.
- The assigned Pac-Man subject, correction sheet, and the metadata/source of the
  supplied A-Maze-ing wheel are the project-specific references. Consult the
  school's copies; those evaluation documents are not included in this repository.

### AI use

ChatGPT/Codex assisted with reviews against the subject, explanations of the game
loop, wall bits, BFS, ghost decisions, collision distance, and Pygame rendering.
It supplied example ghost/pathfinding functions, corrected typing and style,
added docstrings and configuration regression tests, fixed parser edge cases,
and drafted the README and management documents from code, Git history, and the
team's stated responsibilities. Gameplay/highscore fixes in the management
repair guide are instructions, not completed changes.

This describes the assistance visible in this development conversation; each
team member should add any other tools or assistance they used. The team remains
responsible for checking generated material, understanding it, and demonstrating
it during evaluation. Headless checks do not replace visual review or a complete
manual playthrough.

## Packaging and Evaluation Status

A reproducible standalone game packaging script/spec and a gaming-platform
release have not been demonstrated. The Python project metadata is not evidence
that the complete game and assets have been packaged and published. Before
submission, resolve the documented launch, progression, collection, ghost, and
highscore issues, verify the subject's graphics-library restrictions, and test
installation and generator replacement on a clean machine.
