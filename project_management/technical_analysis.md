# Technical analysis and choices

This explains the current implementation. Rationale below describes technical
tradeoffs; it is not a fabricated record of team meetings.

| Choice | Benefit | Tradeoff or remaining issue |
|---|---|---|
| External generator adapter | Keeps the assigned package unmodified and isolates its interface | Must be retested with the evaluator's replacement package |
| Four wall bits per cell | Compact representation shared with the generator | Every move must check source and destination walls |
| Shared Level movement rules | Player and ghosts use the same legal-passage definition | Keep drawing and actors consistent with these rules |
| BFS distances/reachability | Finds reachable cells and shortest paths in equal-cost corridors | Active loop duplicates `pathfinding.distance_map`; avoid divergence |
| Sets of pellet positions | Efficient lookup/removal and no duplicate positions | Collection must use actual arrivals, not a reversible movement anchor |
| Elapsed-time interpolation | Smooth movement independent of ordinary frame-rate changes | Long frames need accurate interaction processing |
| Ghost inheritance | Reuses movement/respawn while changing destination selection | Random GreedyGhost behavior may not meet normal-chase requirements |
| Game state routing | Separates menus, gameplay, pause, and name input | Cross-state transitions must stop inappropriate updates |
| JSON score storage | Human-readable local persistence without a server | Invalid encodings and failed writes need explicit handling |
| Cached maze and scaled canvas | Avoids redrawing static geometry and preserves proportions | Requires visual testing at different window/level sizes |
| TypedDict configuration | Gives consumers precise validated field types | Parser still needs runtime validation of JSON input |

Required behavior to decide next: whether `pacgum` remains a supported count,
whether a save failure returns to the menu or allows retry, and how later levels
receive random seeds. The repair guide describes options; those decisions have
not been represented as already implemented.
