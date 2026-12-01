# Project management

This directory keeps management evidence in three documents. The subject lists
timeline, risk, analysis, and blocker documents as examples, not mandatory
filenames. Those topics are consolidated here after the team removed the
separate files. The correction sheet still requires a clear account of project
organization; document count alone does not pass that criterion.

| Document | Purpose |
|---|---|
| [Team organization](team_organization.md) | Responsibilities, shared interfaces, and proposed workflow |
| [Acceptance tests](acceptance_tests.md) | Current audit, known failures, and remaining checks |
| This README | Retrospective milestones, progress, choices, risks, and remaining plan |

This account uses Git history, the team's edited responsibility document, source
inspection, and actual tests. It does not invent historical meetings, planned
deadlines, or a published release. Both teammates must validate and explain it.

## Responsibilities and coordination

- Abdellatif Nahal (`abdnahal`): game-logic integration, player movement, and ghost
  movement.
- Mohamed Berouak (`mberouak`): display/drawing, the game loop, and configuration
  parsing.

The loop integrates both contributors' work. Interfaces needing agreement
include config values, movement arrival lists, shared wall rules, drawing
coordinates, and save-failure reporting. See [team organization](team_organization.md).

## Retrospective timeline

These are recorded milestones, not proof of an original schedule. No original
estimates or deadlines were supplied, so a planned-versus-actual delay cannot
honestly be calculated.

| Date | Git evidence | Recorded milestone |
|---|---|---|
| 2026-11-02 | `226ed61` | Initial project structure |
| 2026-11-20 | `c6f38b2`, `8419667` | Display/game organization and scaling |
| 2026-11-24–25 | `c9c837e`, `d27154a` | Level implementation |
| 2026-11-26 | `3f17276`, `13416c0`, `44baa90` | Items/ghost rendering, menu/audio, ghost AI/pathfinding |
| 2026-11-28 | `0568674`, `991dc46`, `90203d6` | Shared directions, integration fixes, recorded conflict resolution |
| 2026-11-29 | `7a5e6ad`, `95d8270`, `6d907fb` | Cheats, ghost graphics, HUD improvements |
| 2026-11-30 | `a8ab996`, `4beba69` | Lint work and player-collection fixes |
| 2026-12-01 | Current uncommitted tree | Linux packaging, documentation consolidation, and evaluation audit |

## Current progress and remaining plan

| Workstream | Evidence now | Next acceptance condition |
|---|---|---|
| Tooling | Fresh install/run/debug/clean, required lint, and 22 parser tests pass | Commit intended files and verify the official clone |
| Gameplay | Movement, pellet arrivals, ordinary collisions, pause, cheats, and transitions pass headless checks | Fix long-frame crossings and complete manual playthrough |
| Progression | Three levels run; first level repeats | At least ten levels; randomize later levels |
| Highscores | Top ten, persistence, invalid UTF-8, and save-failure feedback pass | Load scores at startup as V.5 requests |
| Documentation | Required README sections, three management documents, and source docstrings exist | Team validates the management account and explains its implementation |
| Graphics | Screens render headlessly | Resolve MLX equivalence, including mixer/audio APIs |
| Generator | Local-wheel reinstall passes; installed Python files match wheel | Verify the officially assigned attachment |
| Distribution | Root recipe verified; team reports itch.io upload | Record page URL, verify access and target-machine playthrough |

Proposed next sequence: resolve mandatory graphics/progression gaps; repair
remaining robustness/documentation gaps; run manual acceptance; regenerate and
upload; verify the official Git submission. This is remaining work, not a claim
about past planning. No completion date is asserted.

## Technical choices and tradeoffs

| Choice | Reason and tradeoff |
|---|---|
| Shared `Level.can_move()` | Reuses two-sided wall/boundary checks through composition, avoiding inconsistent traversal |
| BFS distances | Measures distance through corridors; the map is shared among ghosts during an update |
| Grid plus fractional position | Enables smooth rendering and buffered turns; collection must use actual arrivals |
| Screen states in `Game` | Separates menu/play/pause/results; timers advance only during active play |
| JSON highscores | Readable storage without a service; file errors and permissions need handling |
| Pygame | Provides events, drawing, audio; API usage needs review against the MLX restriction |
| PyInstaller one-folder build | Bundles runtime/assets while keeping config editable; platform-specific build |

## Risks, blockers, and mitigation

- Three levels and fixed later seeds fail VI.1/VI.7. Add levels and random later
  generation; compare repeated runs.
- Standard MiniLibX has no mixer/audio API. Map every used Pygame API to an allowed
  equivalent and replace unsupported calls before claiming subject IV compliance.
- A 440 ms frame can pass through a stationary ghost. Use bounded simulation
  steps with collision checks in each step, or continuous path collision checks;
  verify ordinary and edible crossings.
- New packaging files are currently untracked. Commit/push intended files; local
  success does not prove they exist in the graded clone.
- The build machine uses glibc 2.39. Test the target machine; rebuild on a suitable
  baseline if necessary.
- No platform URL was supplied. Record the page/access only after a successful
  external download test.

## Issues handled and evidence limits

Current tests confirm the earlier intermediate-pellet and reversal issues,
invalid-UTF-8 score loading, and silent save failures have been addressed. Normal
speed is consistent across tested frame partitions. These results replace stale
failure claims in the previous documentation.

Git contains merges and commit `90203d6` with a conflict-resolution message. The
exact files, discussion, and decision process were not supplied; the team should
explain them from its own recollection. No specific meeting or interpersonal
conflict is asserted here.

## One-minute evaluation tour

1. Explain who built the loop/display/parser and who integrated player/ghost logic.
2. Show two or three milestones from the retrospective timeline.
3. Explain the shared wall rule and movement-arrival interface.
4. Show verified acceptance results and remaining gaps.
5. Demonstrate package regeneration and the uploaded platform download.
