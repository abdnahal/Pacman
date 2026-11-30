# Risk analysis

Owners below are proposed follow-up owners based on the confirmed responsibility
split. Severity reflects evaluation/playability impact rather than a probability
estimate.

| Risk | Severity | Mitigation / acceptance evidence | Proposed owner |
|---|---|---|---|
| Broken console entry point / unverified fresh launch | High | Run/debug commands are corrected; repair console command and test a fresh install | abdnahal |
| Retrospective documents presented as historical planning | High | Keep evidence/proposals distinct; both teammates validate and explain them | Both |
| Skipped or premature pellet collection | High | Process actual cell arrivals; test long frames and reversals | abdnahal |
| Corrupt highscore encoding terminates play | High | Recover from invalid UTF-8 and test the highscore screen | abdnahal |
| Score save silently fails | High | Check write result and show a visible error | abdnahal; mberouak if UI changes |
| Insufficient/randomness-deficient levels | High | At least ten levels; fixed first and random later levels | abdnahal |
| Ghosts fail normal-chase requirement | High | Prefer shortest-path neighbors, randomizing ties if desired | abdnahal |
| Unused documented `pacgum` setting | Medium | Agree on behavior, implement or remove misleading option, then test | Both |
| Long-frame collision tunneling | High | Use synchronized simulation substeps or swept-path checks | abdnahal |
| Library calls violate subject restriction | Critical | Review every used facility against the MLX-equivalence wording | Both |
| Packaged build omits assets/dependencies | Critical | Rebuild and launch on a clean machine without the source checkout | abdnahal, with asset review by mberouak |
| Asset provenance/redistribution uncertain | High | Record origins and permitted redistribution before publication | Both |
| Config extremes cause unusable display or timing | Medium | Test minimum/maximum dimensions, counters, seeds, and malformed inputs | mberouak; abdnahal for gameplay effects |

No deployed build or manual visual sign-off is implied by passing headless tests.
