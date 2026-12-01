# Acceptance tests

Audit date: 2026-12-01. References: Pac-Man subject v1.5 and the supplied Intra
correction sheet. Baseline: working tree based on `4beba69`, including uncommitted
packaging/docs and the team's management-file deletions. This does not certify
that the complete evaluation passes.

Tests used Python 3.13.1, Pygame 2.6.1, Linux x86_64, and dummy SDL video/audio.
Temporary scores and an isolated source copy protected real data and the existing
environment. Subject III.3 says test programs are not submitted or graded.

## Correction-sheet review

| Criterion | Result | Evidence / remaining work |
|---|---|---|
| Basics / submission | Pending final Git submission | Working source exists; packaging files are untracked and docs changes/deletions uncommitted |
| Project management | Consolidated; team presentation required | Three documents cover roles, milestones, choices, risks, progress, and acceptance; no original schedule supplied |
| Root README | Updated | Required first line, three base sections, AI disclosure, six extra sections; deleted-document links removed |
| Makefile | Required targets pass | install/run/debug/clean/lint present; package is additional |
| Code quality | Lint and docstring checks pass | Required lint passes; the four missing ghost.py docstrings were added after the initial audit |
| Usage / CLI | Required entry point passes | Exactly one config argument; zero/two arguments and wrong extension give clear errors without traceback |
| Configuration | 22 regression tests pass | Comments, defaults, bounds, unknown keys, malformed JSON, invalid UTF-8, and missing files |
| Error handling | Tested paths pass; not exhaustive | Config, score and generator failures handled; optional installed console command still raises ImportError |
| Build and run | Fresh-environment checks pass | New venv installed; run starts headlessly; debug enters pdb; clean removes caches |
| Main menu | Headless behavior passes | Start, highscores, instructions, exit present; human visual review still required |
| Level structure | Partial | Four corner ghosts/power pellets and reachable pellets pass; first seed repeats, but later seeds repeat too |
| Player mechanics | Ordinary checks pass; crossing defect | 2,476 cell/direction checks respect walls; arrivals and respawn pass; long-frame collision can be missed |
| Ghost mechanics | Headless behavior passes | Legal moves, BFS fleeing, two-second respawn; VI.3 permits random chase policies |
| Pacgums / super-pacgums | Targeted tests pass | Correct scores, no duplicate collection, six-second power, intermediate arrivals/reversal checked |
| Scoring | Targeted tests pass | Configured normal/power/ghost awards; score/lives retained between levels |
| Cheat mode | Targeted tests pass | F1–F6, repeat guard, new-game reset, disabled mode checked |
| Game progression | Partial | Three transitions reach victory; timer/zero lives lose; pause works; ten-level minimum missing |
| Highscore persistence | Functional pass; startup gap | Top ten, validation, win/loss entry, reload, invalid encoding, save feedback pass; lazy loading differs from V.5 |
| User interface | All states render headlessly | Required HUD/screens/controls exist; small-window readability and full human playthrough still manual |
| Maze generator | Local-wheel reinstall passes | `perfect=False`; installed .py files match supplied wheel; official attachment identity/re-download unverified |
| Object-oriented programming | Supported by inspection | Separate game/level/player/ghost/display/storage classes, shared Level legality, Ghost subclass inheritance |
| Packaging / platform | Local build passes; team reports upload | Root recipe and instructions retained; actual page URL/download access still to be verified |

## Automated and exploratory evidence

- Original audit: flake8 clean; mypy passed for 14 Python files including tests.
  Submission cleanup removes the two test files and unused pathfinding module,
  leaving 11 Python source files.
- `python -m unittest discover -s tests -v`: all 22 parser tests pass.
- Original source AST: 98 class/function/method definitions. The four initially missing
  docstrings (`Ghost.__init__`, `Ghost.moving`, `GreedyGhost`, and
  `GreedyGhost.__init__`) have now been added. After removing the unused BFS
  helper there are 97 source definitions, all documented.
- Temporary gameplay audit: 22 scenarios, 18 pass and four unmet expectations
  (ten levels, later randomness, crossing collisions, startup score loading).
  These counts are not an evaluation grade or coverage percentage.
- 500 ms moves the player 2.2727 cells for one frame, five 100 ms frames, or
  twenty-five 20 ms frames. Both crossed pellets score. Reversing before reaching
  a cell does not collect its pellet.
- Current mazes have four distinct reachable corner spawns/power pellets. Before
  spawn collection, normal/power counts are 116/4, 173/4, and 318/4. Level three
  uses the nearest open cell because its geometric center is blocked.
- Controlled completion emptied pellet sets to verify all configured transitions
  and victory. This was not a full manual playthrough collecting every pellet.
- Missing/malformed JSON starts with defaults and no traceback. Required CLI
  usage errors return 2; invalid extension returns 1.
- A new venv installed in an isolated snapshot including intended uncommitted
  source files. This was not a clone of an already-submitted official repository.
- `make run` starts the main menu headlessly; the test deliberately interrupts it
  after two seconds. `make debug` enters pdb and accepts quit. `make clean`
  removes caches while retaining source/config/assets.
- The supplied generator wheel was reinstalled only in the isolated environment.
  Its installed .py files match the wheel byte for byte and generate a usable
  level. This does not prove identity with the school's assigned download.
- Inspected 1024x768 headless screenshots of the menu, gameplay/HUD, and populated
  top-ten board. Text and required elements are visible at that size. This does
  not replace interactive playtesting or checking other screen sizes.

## Reproduced defects and remaining requirements

| Priority | Finding | Resolution / verification |
|---|---|---|
| Mandatory | Three levels; fixed later seeds | At least ten levels; fixed first seed and random later seeds; compare two runs |
| Mandatory | MLX-equivalence unresolved | Standard MiniLibX has no mixer/audio calls; audit Pygame APIs and replace unsupported ones |
| Functional | Long-frame ghost crossing | Player x=0 crosses frozen ghost x=1 and ends x=2 in 440 ms with no life lost; add substeps or swept collisions |
| Literal V.5 | No startup score load | Load/validate scores at initialization, retaining reload/save behavior |
| Distribution | Team reports upload; access unverified | Record URL/access and perform actual download/launch test |
| Ancillary | Broken installed `pacman` command | Repair/remove `pacman:main`; required `python3 pac-man.py config.json` already works |

`pacgum` is parsed but unused. V.2 only suggests this key and does not define a
required pellet-count control. Document this truthfully. GreedyGhost's random
normal movement is not automatically a failure: VI.3 explicitly permits random
chase behavior.

The [standard MiniLibX public API](https://github.com/42Paris/minilibx-linux/blob/master/mlx.h)
has no audio interface. `pygame.mixer.Sound` and music playback have no equivalent
standard MiniLibX call. Pygame selection alone does not satisfy subject IV's
function-by-function equivalence rule.

## Package and manual acceptance

The Linux ZIP includes Python/dependencies, generator modules, assets, external
config, launcher, player instructions, and itch manifest. Isolated extracted
startup passed without the project virtualenv, including launch from `/` and a
path with spaces. ZIP integrity, executable mode metadata, config, and asset
hashes passed. The build uses glibc 2.39; other distributions need separate tests.
The root `./package.sh` was also run again during this audit to verify rebuilding
and include the corrected team credits in the player instructions.

Before marking the project ready:

1. Resolve the mandatory/functional findings and run affected regressions.
2. Play all final levels without skipping: win/loss, ghosts, scores, resizing,
   warning readability, visual quality, and audio quality.
3. Review native resource cleanup/leaks with an appropriate tool. No native leak
   analysis was performed; lint does not certify this criterion.
4. Confirm/reinstall the officially assigned generator attachment.
5. Regenerate with `make package`, test on the target machine, and upload.
6. Record the actual platform URL here and in the root README; test external
   download access. No URL is invented while publication is unverified.
7. Commit/push deliverables and verify install/run from the official clone. Keep
   local test programs separately per subject III.3.

## Submission cleanup verification

At the team's request, removed the unused `pathfinding.py`, two unused background
images, two unused original audio files, and the local test directory. A temporary
external backup preserves those files and the previous release ZIP. The active
BFS remains in `Game._player_distances()`; gameplay behavior was not changed.

After removing them, flake8 and mypy pass for the remaining 11 Python files. All
97 source definitions have docstrings. All 22 parser tests pass from the external
backup. Headless checks exercised all three levels, ghost updates, drawing,
audio loading, menus/results, and temporary highscore persistence. Package
regeneration, ZIP integrity, removal of obsolete assets, and extracted headless
startup also passed.

Generated builds, caches, and `.venv/` were then removed to leave only source and
submission support files. `make install` recreates the environment; `make package`
regenerates the archive. The team reports an itch.io upload; the page URL and
independent download test remain outstanding. Cleanup does not resolve the
gameplay/subject gaps recorded above.
