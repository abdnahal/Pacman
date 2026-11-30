from .types import Direction, MazeGrid, Position
from .maze import MazeError
from typing import List
from collections import deque


class Level:
    """Own maze traversal rules, spawn positions, and remaining pellets."""
    def __init__(self, maze: MazeGrid) -> None:
        """Validate the maze and populate reachable cells and collectibles.

        Raise MazeError for malformed cells or insufficient spawn positions.
        """
        self.maze = maze
        if not self.maze:
            raise MazeError("Empty Maze!")
        self.width = len(maze[0])
        self.height = len(maze)
        if self.width == 0 or self.height == 0:
            raise MazeError("Width and height should be positive!")
        if not all(len(row) == self.width for row in maze):
            raise MazeError("Rows must have the same size")

        for row in maze:
            if not all(type(cell) is int and 0 <= cell <= 15 for cell in row):
                raise MazeError("Cells must be integers between 0 and 15")

        self.collectible: set[Position] = set()
        self.player_spawn = self._find_center_spawn(self.maze)
        self.reachable = self.reachable_from(self.player_spawn)
        self.ghost_spawn = self._get_corners()
        self.super_pacgums = set(self.ghost_spawn)
        self.pacgums: set[Position] = (self.reachable - self.super_pacgums)

    def in_bounds(self, position: Position) -> bool:
        """Return whether an (x, y) position lies inside the maze."""
        x, y = position
        return 0 <= x < self.width and 0 <= y < self.height

    def is_walk(self, position: Position) -> bool:
        """Return whether a position is in bounds and not fully enclosed."""
        if not self.in_bounds(position):
            return False
        x, y = position
        return True if self.maze[y][x] != 15 else False

    def can_move(self, position: Position, direction: Direction) -> bool:
        """Return whether both sides of a neighboring passage are open."""
        if not self.in_bounds(position) or not self.is_walk(position):
            return False
        x, y = position
        dx, dy = direction.delta
        if (not self.in_bounds((x + dx, y + dy))
                or not self.is_walk((x + dx, y + dy))):
            return False
        source_cell = self.maze[y][x]
        destination_cell = self.maze[dy + y][dx + x]
        source_blocked = source_cell & direction.wall_bit
        destination_blocked = destination_cell & direction.opposite().wall_bit
        if source_blocked or destination_blocked:
            return False
        return True

    def neighbors(self, position: Position) -> List[Position]:
        """Return the neighboring positions reachable in one legal move."""
        jiran = []
        for direction in Direction:
            if self.can_move(position, direction):
                dx, dy = direction.delta
                x, y = position
                jiran.append((dx + x, dy + y))
        return jiran

    def reachable_from(self, start: Position) -> set[Position]:
        """Find reachable positions with breadth-first search.

        Return an empty set when the starting position is not walkable.
        """
        if not self.is_walk(start):
            return set()

        queue = deque([start])
        visited = set([start])

        while queue:
            pos = queue.popleft()
            for neighbor in self.neighbors(pos):
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append(neighbor)
        return visited

    def _get_corners(self) -> List[Position]:
        """Choose four distinct reachable spawns near the maze corners.

        Exclude the player spawn and leave the reachable set unchanged.
        """
        targets = [
            (0, 0),
            (self.width - 1, 0),
            (0, self.height - 1),
            (self.width - 1, self.height - 1),
        ]
        corners = []
        available = self.reachable.copy() - set([self.player_spawn])
        if len(available) < 4:
            raise MazeError("Need four reachable cells for ghost spawns")
        for target in targets:
            if target in available:
                chosen = target
            else:
                chosen = min(available, key=lambda pos: (abs(
                    target[0] - pos[0]) + abs(target[1] - pos[1])))
            corners.append(chosen)
            available.remove(chosen)
        if len(set(corners)) != 4:
            raise MazeError("Insufficient corners for ghost spawn!")
        return corners

    def collect(self, position: Position) -> str | None:
        """Remove a pellet and return 'normal', 'super', or None."""
        if position in self.pacgums:
            self.pacgums.remove(position)
            return "normal"
        elif position in self.super_pacgums:
            self.super_pacgums.remove(position)
            return 'super'
        return None

    def is_complete(self) -> bool:
        """Return whether all normal and super pellets have been eaten."""
        return (not self.super_pacgums and not self.pacgums)

    @staticmethod
    def _find_center_spawn(maze: MazeGrid) -> Position:
        """Choose the open cell nearest the center, or raise MazeError."""
        height = len(maze)
        width = len(maze[0])
        center_x = width // 2
        center_y = height // 2
        open_cells = [
            (x, y)
            for y in range(height)
            for x in range(width)
            if maze[y][x] != 15
        ]
        if not open_cells:
            raise MazeError("Maze has no walkable player spawn")
        return min(
            open_cells,
            key=lambda position: (
                abs(position[0] - center_x) + abs(position[1] - center_y),
                abs(position[0] - center_x),
                abs(position[1] - center_y),
            ),
        )
