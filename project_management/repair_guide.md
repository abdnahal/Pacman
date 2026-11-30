# Gameplay and robustness repair guide

These are proposed edits for the team to implement and understand. This
documentation update does not apply them to the Python files. Apply one change,
run its regression checks, and then update the blocker/progress documents.

## 1. Collect actual cell arrivals (B02 and B03)

### Why the current code fails

`Player.update()` can cross multiple cells, but `Game` calls collection only once
using the final `grid_x/grid_y`. Intermediate items are skipped. Reversal also
moves the grid anchor to the other end of the current passage while keeping the
same fractional position, so reading that anchor can collect an unreached item.

For example, a player at x=1.4 can be represented as anchor 1, right, progress 0.4,
or anchor 2, left, progress 0.6. Neither representation means the player has
just arrived at cell 2.

### A. Return completed arrivals from Player.update

In `pacman/player.py`, import `Position` with the existing types:

```python
from .types import Direction, MazeGrid, Position
```

Change the return type and initialize a fresh list after the docstring:

```python
def update(self, frame_time: int, tile_size: int) -> list[Position]:
    """Advance movement and return cell arrivals in travel order."""
    arrivals: list[Position] = []
    # Existing reversal and movement code follows.
```

In the `if self.movement_progress >= 1.0` branch, record the new cell immediately
after updating the grid position:

```python
self.grid_x += dx
self.grid_y += dy
self.movement_progress = 0.0
arrivals.append((self.grid_x, self.grid_y))
```

Do not append from the reversal branch: changing the anchor is not an arrival.
At the end of the method, after updating fractional coordinates, add:

```python
return arrivals
```

### B. Let collection accept an explicit position

Preserve the existing no-argument calls at initial spawn and level transitions:

```python
def _collect_player_item(self, position: Position | None = None) -> None:
    """Collect at a completed arrival, or at the player's spawn."""
    assert self.level is not None
    assert self.player is not None
    if position is None:
        position = (self.player.grid_x, self.player.grid_y)
    item = self.level.collect(position)
    if item == "normal":
        self.score += self.config["points_per_pacgum"]
    elif item == "super":
        self.score += self.config["points_per_super_pacgum"]
        self.frightened_remaining = 6.0
```

`Position` is already imported in `game.py`.

### C. Consume arrivals in the game loop

Replace the existing movement call with:

```python
arrivals = self.player.update(frame_time, self.tile_size)
```

Keep the timer decrements in their existing place. Replace the unconditional
per-frame `_collect_player_item()` call with:

```python
for position in arrivals:
    self._collect_player_item(position)
```

Keep item handling before collision checks. Leave the initial-spawn calls in
`start_game()` and `_complete_level()` intact. Never collect repeatedly from the
current grid anchor in the regular update loop.

### Regression checks

Use an open 5x5 Level, a player at `(1, 2)`, a speed of 100 pixels/second, and a
tile size of 10 pixels. Remove the starting pellet before testing movement.

- Moving right for 200 ms should report `[(2, 2), (3, 2)]`; collect both and check
  that the score increases twice.
- Move right for 40 ms, request left, and update with 0 ms. The fractional x stays
  at 1.4, the returned list is empty, and the pellet at `(2, 2)` remains.
- After reversing, continue to an actual cell arrival and verify its position.
- Staying still returns an empty list and awards no repeat points.
- An already eaten item returns None and never awards points twice.
- Check a multi-cell traversal including a super pellet before a ghost contact.

Returning arrivals fixes collection bookkeeping, not exact timing of every
interaction in a long frame. Collision tunneling requires separate work (B10).

## 2. Recover from invalid UTF-8 highscores (B04)

In `HighScoreStore.load()`, extend the existing exception tuple:

```python
except (OSError, json.JSONDecodeError, UnicodeDecodeError):
    return []
```

`UnicodeDecodeError` can occur while reading the text, before JSON decoding.
Catching only `JSONDecodeError` therefore cannot handle this failure.

Test with a temporary score file containing `b"\xff\xfe"`: `load()` should return
an empty list, and opening the highscore screen must keep the application alive.
Also retain tests for valid entries, malformed JSON, missing files, and the top
10 ordering. With this recovery policy, adding a valid score can replace corrupt
contents; use disposable files for that test.

## 3. Report a failed score write (B05)

`HighScoreStore.add()` already returns False when a write fails. `handle_name()`
currently discards that result. A minimal fix can reuse the existing main-menu
error display, without adding another screen:

```python
if event.key == pygame.K_RETURN:
    self.play_ui_sound(self.select_sound)
    name = self.name.strip()
    self.error_message = ""
    if name and not self.highscores.add(name, self.score):
        self.error_message = "Could not save your score. Check the score file."
    self.state = STATE_MENU
```

Replace only the Enter branch; retain the Backspace and text-input branches.
`draw_menu()` already displays `error_message`, so the failure becomes visible.
Blank names keep the existing skip-save behavior.

A retry option is an alternative: remain in STATE_NAME after failure and ask the
display owner to show the error there. Simply remaining in STATE_NAME is not
enough because `draw_name()` currently does not draw `error_message`.

Test a failed write by making the configured score destination an existing
temporary directory, or by mocking `Path.write_text()` to raise PermissionError.
Verify that a failed save displays an error and that a successful save does not.

## 4. Make normal ghost behavior reliably chase (B08)

`GreedyGhost` currently chooses random neighbors and can move farther from the
player. To retain variety while always chasing, replace its `close` selection
with random selection among equally short paths:

```python
best_distance = min(distances[position] for position in candidates)
best = [position for position in candidates
        if distances[position] == best_distance]
return choice(best)
```

Keep the existing inactive/no-candidate checks and delegation to the parent's
frightened behavior. Update the class docstring to describe the new policy.

Test that normal selected moves have the minimum candidate distance, while
frightened moves have the maximum. All choices must still come from
`level.neighbors()`. Different ghost personalities are optional; predictable
correct movement is the first acceptance target.

## 5. Resolve the pacgum configuration contract (B09)

The parser accepts `pacgum`, but `Level` fills reachable corridors independently.
The README now states this limitation instead of claiming that the setting works.
Decide together whether to remove the unused setting or implement an explicit
placement policy. Any new count policy must preserve the subject's requirement
for dots in most corridors, never place unreachable items, and never select more
unique positions than are available. Update parser tests and documentation with
the chosen behavior. No policy has been silently selected in this guide.

## 6. Improve collision timing separately (B10)

Checking positions twice per frame can miss characters that cross between those
checks. For a later robustness change, advance player and ghosts on synchronized
small simulation steps and resolve item/contact events during those steps, or
implement continuous collision checks along movement segments. Do not simply
replace a long elapsed time with a smaller value: discarding time changes speeds
and level timers. Test head-on crossings and power-pellet/contact ordering under
an intentionally long frame.

## Verification after each implementation change

```bash
make lint
uv run python -m unittest discover -s tests -v
```

Add gameplay/highscore regressions as the repairs are implemented; the existing
committed suite currently tests configuration parsing only. After the checks,
update the matching blocker status, README limitations, and acceptance results.
