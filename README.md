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
levels after the first. See [acceptance results](project_management/acceptance_tests.md)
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
The required script entry point is supported; the optional console command needs
repair before advertising it. Installation and headless launch were verified in
an isolated copy with a new virtual environment on 2026-12-01.

### Quality checks and tests

```bash
make lint
```

`make lint` runs flake8 and mypy with the subject's required flags. The parser
development suite had 22 tests covering defaults, comments, validation, file
errors, and preservation of default data. It was kept outside this submission
during cleanup: subject III.3 says test programs are not submitted or graded.
The remaining source tree contains 11 Python files.
For a pip-installed environment, install `flake8`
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

Missing files, ordinary read errors, malformed JSON, invalid UTF-8, and invalid
entries are handled by ignoring unusable data. Failed writes return `False`, and
the name-entry handler displays a save-failure message in the main menu. These
paths passed the current audit. One literal requirement remains: scores are
loaded when the board is shown or a score is saved, rather than at application
startup as subject V.5 requests.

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

Reinstallation from the supplied wheel was tested in an isolated environment;
its installed Python sources match the wheel byte for byte. Re-downloading the
official attachment and confirming that it is the assigned artifact remain
evaluation checks.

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
player. `GreedyGhost` chooses randomly among neighbors within four BFS steps of
the player when available, otherwise among all legal neighbors. It can move away
on an individual step; subject VI.3 explicitly allows a random chase policy.
Frightened ghosts choose neighbors with the
largest distance. Power pellets enable a six-second frightened period; eaten
ghosts return to their original spawn after two seconds. A damaging collision
resets actors and grants 1.5 seconds of player protection.

Collision checks compare fractional positions within a distance of 0.6 cells.
`Player.update()` returns every cell actually reached; the loop collects each
arrival once. Tests confirm intermediate pellets are collected, reversal does
not collect an unvisited cell, and speed is independent of tested frame splits.
One defect remains: position-only collision sampling misses some crossings in
long frames. A 440 ms update crossed a stationary ghost without losing a life.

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
Menu actions use `menu_move.wav` and `menu_select.wav`. Unused original music
files and background examples were removed during submission cleanup. Record
asset origins and redistribution permissions before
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

`Game` owns the level, player, ghosts, display, and highscore store. Player and
ghost traversal share `Level.can_move()` through direct calls or `neighbors()`.
`GreedyGhost` inherits movement/respawn behavior from `Ghost`. Display reads the
objects' state to produce frames. `Game._player_distances()` supplies the BFS
distance map used by the active loop. The unused duplicate `pathfinding.py`
module was removed during submission cleanup.

## Project Management

The responsibility split recorded in the team's current organization document is:

- **abdnahal (Abdellatif Nahal):** game-logic integration, ghost movement, and
  player movement.
- **mberouak (Mohamed Berouak):** display/drawing, the game loop, and configuration
  parsing.

The [management directory](project_management/README.md) now consolidates the
commit-backed timeline, current progress, technical choices, risks, and remaining
work in its README. Separate documents cover responsibilities and acceptance
results. The timeline is retrospective, not an original schedule. The team must
confirm the account and explain the implementation during evaluation.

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
team's stated responsibilities. The team applied gameplay/highscore fixes, which
were then checked with headless tests. Codex also added the PyInstaller packaging
script/spec, launch instructions and itch manifest, built and tested the Linux
archive, and updated the remaining documentation after the team's cleanup.

This describes the assistance visible in this development conversation; each
team member should add any other tools or assistance they used. The team remains
responsible for checking generated material, understanding it, and demonstrating
it during evaluation. Headless checks do not replace visual review or a complete
manual playthrough.

## Packaging and Evaluation Status

### Build a Linux release

On Linux x86_64 with `uv` installed and the assigned generator wheel present:

```bash
./package.sh
# Equivalent: make package
```

The script synchronizes the locked dependencies, builds `pac-man.py` using the
root `pacman.spec`, and produces `dist/pacman-linux-x86_64.zip`. PyInstaller is a
development dependency in `pyproject.toml` and `uv.lock`. The spec explicitly
includes the dynamically imported maze generator and the images/sounds folders.
The build uses the script entry point, independently of the installed Python
console command described above.

The archive contains the executable, its `_internal` dependencies/assets, an
editable `config.json`, `play.sh`, `PLAYING.txt`, `BUILD_INFO.txt`, and an itch app
manifest. Python and uv are not needed to play. The release directory is replaced
on each build: keep personal scores and configuration outside `dist/`.

Extract the ZIP into a writable folder and run `./play.sh` there. If the extractor
loses executable permissions, run `chmod +x play.sh pacman`. The launcher sets the
working directory so configuration and score paths resolve beside the game.
Do not move the executable away from `_internal`. For custom settings, run
`./pacman /absolute/path/to/custom.json` from the extracted folder.

This is a Linux x86_64 build, not a Windows executable. `BUILD_INFO.txt` records
the build system's libc and Python versions; test the artifact on the target
Linux distribution. Build on an older compatible distribution if the target
reports a missing GLIBC version. Font availability can affect appearance.

### Upload to itch.io

1. Create a new itch.io project, classified as a game, with kind Downloadable.
2. Set it to free and upload `dist/pacman-linux-x86_64.zip`; tag the file Linux.
3. Add a title, description, screenshots, and the launch instructions from
   `PLAYING.txt`. The current release contains three configured levels.
4. For evaluation, use Public with "Unlisted in search & browse", or Restricted
   with evaluator access. Draft mode is for preparing the page.
5. Download the uploaded ZIP again and test it. Record the final page URL here
   and in `project_management/acceptance_tests.md` once it exists.

The `.itch.toml` action launches `play.sh` in the itch desktop app. Upload the ZIP
as generated so the manifest stays at its root. The desktop-app integration
requires an actual itch installation test.

The team reports that the game has been uploaded to itch.io. The page URL has
not yet been supplied for this document or an independent download check. Use
the existing project page to replace the ZIP after later fixes.

References: [PyInstaller](https://pyinstaller.org/en/stable/usage.html),
[itch.io project setup](https://itch.io/docs/creators/getting-started),
[itch.io access control](https://itch.io/docs/creators/access-control).

Packaging does not establish full subject compliance. The current config still
has three fixed-seed levels rather than at least ten with random later levels.
The team reports publication; download access and a target-machine playthrough
remain unverified. The
MLX-equivalence restriction is a significant unresolved issue: the game uses
Pygame mixer/audio and higher-level graphics APIs, and the standard
[MiniLibX API](https://github.com/42Paris/minilibx-linux/blob/master/mlx.h) has no
audio API. Do not assume that using Pygame automatically satisfies subject IV.
Every used library function needs an allowed equivalent or must be replaced.

The built ZIP passed archive/asset checks and isolated headless startup outside
the repository. All three levels were separately exercised from source with the
packaged assets. See the dated audit in
[acceptance results](project_management/acceptance_tests.md) for test scope and
remaining manual checks.

### Rebuild and unpack during evaluation

From a fresh source checkout:

```bash
make install
make lint
make package
```

The ZIP is created at `dist/pacman-linux-x86_64.zip`. Extract it into an empty
directory, for example using Python's standard-library ZIP command:

```bash
python3 -m zipfile -e dist/pacman-linux-x86_64.zip /tmp/pacman-evaluation
cd /tmp/pacman-evaluation
chmod +x play.sh pacman
./play.sh
```

Choose a fresh extraction directory each time to avoid mixing releases. Python's
ZIP extraction does not restore executable permission, hence the explicit
`chmod`. Keep `_internal/`, the executable, config, and launcher together. To
show configuration changes, edit the extracted `config.json` and relaunch.
Unpacking retrieves the playable bundle; the original Python source is in Git.
No online re-upload of the evaluation rebuild is required by the correction sheet.

Generated `build/`, `dist/`, caches, and `.venv/` were removed after validation to
leave the submission tree clean. `make install` and `make package` recreate them.

## Submission contents

Subject VII and X require the full source in the evaluation Git repository and
the packaging script/spec at its root. For this implementation, submit:

| Files | Why they are needed |
|---|---|
| `pac-man.py`, `pacman/*.py` | Required entry point and full game source |
| `config.json` | Editable example configuration |
| `Makefile`, `.flake8`, `.gitignore` | Required commands, lint configuration, artifact exclusions |
| `README.md` | Required English documentation and all six additional sections |
| `project_management/README.md`, `team_organization.md`, `acceptance_tests.md` within that directory | Management evidence, responsibility split, and acceptance plan/results |
| `pyproject.toml`, `uv.lock`, `.python-version`, `requirements.txt` | Dependencies, locked installation, Python selection, and documented pip alternative |
| `mazegenerator-2.1.0-py3-none-any.whl` | Assigned external dependency used by the local-path install configuration |
| Runtime files in `images/` and `sounds/` | Assets required by the game; keeping both complete folders is sufficient |
| `package.sh`, `pacman.spec`, `play.sh`, `.itch.toml`, `PLAYING.txt` | Rebuild recipe and the files it copies into the release |

The subject gives examples of management documents, not mandatory filenames for
each example. The three remaining documents must still provide convincing
evidence of how the team managed the work; document count alone does not pass
that criterion.

Do not submit `.venv/`, `__pycache__/`, tool caches, personal `highscores.json`,
`build/`, or `dist/` as source artifacts. The generated ZIP belongs on the gaming
platform; the script/spec belong in Git. The subject PDF and correction HTML are
references, not requested deliverables. Subject III.3 explicitly says test
programs are not submitted or graded; development tests were removed from the
submission tree and retained in a temporary external backup.

Unused `images/example.png`, `images/menu_background.png`,
`sounds/background audio.mp3`, `sounds/ingame audio.mp3`, and the duplicate
`pacman/pathfinding.py` were removed. The remaining asset folders are needed at
runtime. Git metadata and editor-managed hidden directories are local workspace
infrastructure, not game deliverables.

Before evaluation, commit and push the intended source, documentation, and
packaging files to the official repository. Local untracked files are absent
from a fresh clone. Verify that clone and the platform download; neither a local
working directory nor a ZIP alone is the complete submission.
