# Project management

This directory records the team's confirmed responsibilities, evidence from Git,
the current review, and proposed remaining work. It was assembled during the
2026-11-30 preparation review. It does not claim that a historical planning board,
meeting schedule, or release already existed.

| Document | Purpose |
|---|---|
| [Team organization](team_organization.md) | Responsibility split and proposed review workflow |
| [Timeline](timeline.md) | Commit-backed milestones and remaining sequence |
| [Progress tracking](progress_tracking.md) | Current implementation and evaluation status |
| [Technical analysis](technical_analysis.md) | Architecture choices and tradeoffs |
| [Risk analysis](risk_analysis.md) | Failure risks, mitigations, and proposed owners |
| [Acceptance tests](acceptance_tests.md) | Verified checks, reproduced defects, and manual checks |
| [Blocking points](blocking_points.md) | Open blockers and evidence needed to close them |
| [Repair guide](repair_guide.md) | Instructions for the gameplay and robustness fixes |

## One-minute evaluation tour

1. Explain the split: mberouak owns display and parsing; abdnahal owns the rest.
2. Show the commit-backed milestones in the timeline.
3. Explain shared wall rules, BFS, and the separation between game state and drawing.
4. Show the parser tests and lint results, distinguishing automated checks from
   manual acceptance work.
5. Show the open-blocker list and explain what changed when each item is closed.

The team must confirm any proposed assignments and fill in actual completion
commits/results as work proceeds. Do not mark an item complete merely because a
fix is described. No release date or historical meeting decisions were supplied.
