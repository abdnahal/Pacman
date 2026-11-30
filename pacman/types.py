from enum import Enum


Position = tuple[int, int]
MazeGrid = list[list[int]]


class Direction(Enum):
    """Represent cardinal movement with the corresponding maze wall bit."""
    UP = 1
    RIGHT = 2
    DOWN = 4
    LEFT = 8

    @property
    def delta(self) -> Position:
        """Return the horizontal and vertical offsets for one cell."""
        offsets = {
            Direction.UP: (0, -1),
            Direction.DOWN: (0, 1),
            Direction.RIGHT: (1, 0),
            Direction.LEFT: (-1, 0)
        }
        return offsets[self]

    @property
    def wall_bit(self) -> int:
        """Return the bit used to test this direction in a maze cell."""
        return self.value

    def opposite(self) -> "Direction":
        """Return the direction that enters the source cell again."""
        opps = {
            Direction.UP: Direction.DOWN,
            Direction.DOWN: Direction.UP,
            Direction.LEFT: Direction.RIGHT,
            Direction.RIGHT: Direction.LEFT,
        }
        return opps[self]
