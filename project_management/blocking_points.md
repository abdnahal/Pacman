# Blocking points and integration issues

## Open items

| ID | Evidence | Resolution needed |
|---|---|---|
| B01 | Run/debug now target the script; console command still targets missing `pacman.main` | Repair console entry point and demonstrate clean-install launch |
| B02 | A two-cell movement update leaves the intermediate pellet behind | Return/process every actual cell arrival |
| B03 | Mid-cell reversal changes the grid anchor and collects an unreached pellet | Collect only arrivals; retain separate spawn collection |
| B04 | Invalid UTF-8 score data raises UnicodeDecodeError | Catch decoding failures and recover consistently |
| B05 | `handle_name()` ignores `HighScoreStore.add()` returning False | Report save failure visibly and test that path |
| B06 | Checked-in configuration has three fixed-seed levels | Provide at least ten, with random levels after the first |
| B07 | No verified game-platform build/packaging procedure | Add reproducible packaging, assets, instructions, and platform location |
| B08 | GreedyGhost can choose moves away from the player while normal | Agree on chase behavior; test it |
| B09 | `pacgum` is parsed but unused in placement | Resolve the config/gameplay contract and its documentation |
| B10 | Collision checks sample positions before/after ghost movement | Test crossings during long frames and improve simulation if needed |
| B11 | MLX-equivalence and clean generator replacement not demonstrated | Complete subject-compliance review and clean-environment checks |

## Resolved during the preparation review

- Makefile run/debug commands now target `pac-man.py config.json`; the installed
  console entry point remains open.
- Added docstrings throughout the implementation and tests.
- Added parser regressions and corrected comment handling inside strings,
  standalone slash comments, invalid UTF-8, and filename-extension checks.
- Added warnings for defaulted settings and truncated level arrays.
- Replaced an incomplete README and created this management directory. The team
  still needs to validate the documents; their existence is not a guarantee that
  an evaluator will accept the project-management presentation.

## Conflict evidence

Git includes commit `90203d6` with a conflict-resolution message and several
branch merges. The exact conflicting files, discussion, and decision process
were not supplied, so they are not invented here. The team should add a factual
account if relevant. No interpersonal conflict is asserted.
