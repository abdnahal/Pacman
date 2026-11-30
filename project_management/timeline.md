# Timeline

## Observed development milestones

This is a retrospective reconstructed with `git log --reverse --date=short`.
Dates and summaries describe recorded commits, not original deadlines or proof
that a feature met every acceptance criterion at that date.

| Date | Recorded milestone | Example commit |
|---|---|---|
| 2026-11-02 | Initial repository/structure work | `fd6e315`, `226ed61` |
| 2026-11-20 | Display/game organization and scaling changes | `c6f38b2`, `8419667` |
| 2026-11-24 | Level work introduced | `c9c837e` |
| 2026-11-25 | Level-class completion recorded | `d27154a` |
| 2026-11-26 | Pellet/ghost rendering, menus/audio, ghost AI/pathfinding | `3f17276`, `13416c0`, `44baa90` |
| 2026-11-27 | Branch integration and structure work | `36a6128`, `1ba8593` |
| 2026-11-28 | Direction enum, entry point, ghost/display integration fixes | `0568674`, `991dc46`, `3ea7b3b` |
| 2026-11-29 | Cheats, ghost graphics, main menu, HUD | `7a5e6ad`, `95d8270`, `6d907fb` |
| 2026-11-30 | Integration and lint commit | `c157256`, `a8ab996` |
| Preparation review | Docstrings, 22 parser tests/fixes, documentation and readiness audit | Working-tree changes; record commits after committing |

## Proposed remaining sequence

No original deadline or estimated durations were supplied. The following is a
new dependency-based plan, not a claim about past planning.

1. Validate these documents, test the corrected Makefile launch targets, and
   repair the installed console entry point.
2. Fix collection events, highscore recovery/reporting, and normal ghost chase.
3. Implement at least ten levels, later-level randomness, and decide `pacgum` semantics.
4. Run automated regressions and a full manual win/loss/pause/highscore cycle.
5. Validate allowed library calls and generator replacement in a clean environment.
6. Build a distributable with assets/configuration, publish it, and test installation.
7. Record final results, update documentation, and rehearse the evaluation tour.

Current progress against this proposed plan is tracked in
[progress_tracking.md](progress_tracking.md).
