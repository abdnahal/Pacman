import pygame
from .level import Level
from .types import Direction, MazeGrid, Position


DIRECTIONS = {
    pygame.K_UP: Direction.UP,
    pygame.K_RIGHT: Direction.RIGHT,
    pygame.K_DOWN: Direction.DOWN,
    pygame.K_LEFT: Direction.LEFT,
}


class Player:
    """Track buffered input and continuous movement through the maze."""
    def __init__(
        self, x: int, y: int, move_speed: float, maze: MazeGrid, level: Level,
    ) -> None:
        """Initialize grid and drawing positions with a speed in pixels/s."""
        self.grid_x = x
        self.grid_y = y
        self.render_x = float(x)
        self.render_y = float(y)
        self.current_direction: Direction | None = None
        self.requested_direction: Direction | None = None
        self.movement_progress = 0.0
        self.move_speed = move_speed
        self.angle = 0
        self.maze = maze
        self.level = level

    def set_direction(self, key: int) -> None:
        """Remember a requested direction when an arrow key is pressed."""
        if key in DIRECTIONS:
            self.requested_direction = DIRECTIONS[key]

    def update(self, frame_time: int, tile_size: int) -> list[Position]:
        """Advance movement using elapsed milliseconds and tile size.

        Apply buffered turns at cell centers and allow mid-passage reversal.
        Update fractional drawing coordinates after consuming the movement.
        """
        arrivals = []
        if (self.current_direction is not None
                and self.requested_direction is not None):
            current_dx, current_dy = self.current_direction.delta
            requested_dx, requested_dy = self.requested_direction.delta
            if (current_dx, current_dy) == (-requested_dx, -requested_dy):
                self.grid_x += current_dx
                self.grid_y += current_dy
                self.movement_progress = 1.0 - self.movement_progress
                self.current_direction = self.requested_direction

        distance = self.move_speed * frame_time / 1000 / tile_size
        while distance > 0:
            if self.current_direction is None:
                if self.requested_direction is None or not self.level.can_move(
                    (self.grid_x, self.grid_y), self.requested_direction
                ):
                    break
                self.current_direction = self.requested_direction

            if (self.movement_progress == 0
                    and self.requested_direction is not None):
                if self.level.can_move((self.grid_x, self.grid_y),
                                       self.requested_direction):
                    self.current_direction = self.requested_direction

            dx, dy = self.current_direction.delta
            distance_to_next = 1.0 - self.movement_progress
            step = min(distance, distance_to_next)
            self.movement_progress += step
            distance -= step

            if self.movement_progress >= 1.0:
                previous_direction = self.current_direction
                self.grid_x += dx
                self.grid_y += dy
                self.movement_progress = 0.0
                arrivals.append((self.grid_x, self.grid_y))
                if (self.requested_direction is not None
                    and self.level.can_move(
                        (self.grid_x, self.grid_y), self.requested_direction
                        )):
                    self.current_direction = self.requested_direction
                elif self.level.can_move((self.grid_x, self.grid_y),
                                         previous_direction):
                    self.current_direction = previous_direction
                else:
                    self.current_direction = None

        if self.current_direction is None:
            self.render_x = float(self.grid_x)
            self.render_y = float(self.grid_y)
        else:
            dx, dy = self.current_direction.delta
            if dx == 1:
                self.angle = 0
            elif dx == -1:
                self.angle = 180
            elif dy == -1:
                self.angle = 90
            else:
                self.angle = 270
            self.render_x = self.grid_x + dx * self.movement_progress
            self.render_y = self.grid_y + dy * self.movement_progress
        return arrivals
