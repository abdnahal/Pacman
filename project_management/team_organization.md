# Team organization

## Confirmed responsibility split

The developer explicitly supplied this split during the preparation review.
Names/logins are supported by the repository's author metadata.

| Member | Primary responsibility |
|---|---|
| Abdellatif Nahal (`abdnahal`) | All work outside display and parsing: level model, movement, ghosts, scoring, lives, persistence, integration, and remaining delivery work |
| Mohamed Berouak (`mberouak`) | Display/drawing and configuration parsing |

`game.py` contains both rendering helpers and gameplay coordination, so file
ownership alone cannot describe this split. Commits may touch integration code
across both areas. AI-assisted parser/type/docstring fixes are disclosed in the
root README and do not change the team's responsibility assignment.

## Interfaces to coordinate

- Parser returns `GameConfig` and warning strings; gameplay consumes those values.
- Level owns wall checks, spawn positions, and remaining collectible positions.
- Player/ghosts expose grid and fractional positions; Display reads them.
- Game owns score, lives, timers, states, and consequences of collisions.
- HighScoreStore reports save success; Game must expose failures through the UI.

## Proposed workflow from this review onward

1. Record an issue and acceptance condition before changing shared behavior.
2. Agree on changes to return values, position meanings, and display inputs.
3. Implement on the relevant branch and run lint plus affected tests.
4. Have the teammate review the interface and demonstrate the behavior together.
5. Record the result and commit in progress tracking before calling it complete.

The repository contains merges between `berouak` and `Abdellatif-Nahal` branches.
That is evidence of branch integration, not proof that every change received a
formal peer review. No historical meeting cadence was supplied.
