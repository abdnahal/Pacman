from collections.abc import Iterable, Sequence
from pathlib import Path

import pygame

from .ghost import Ghost
from .player import Player
from .types import MazeGrid, Position


IMAGES_DIR = Path(__file__).resolve().parent.parent / "images"
BLACK = (0, 0, 0)
YELLOW = (255, 220, 0)
WHITE = (255, 255, 255)
PACGUM = (255, 220, 190)
SUPER_PACGUM = (255, 255, 120)
GHOST_FRAME_RECTS = (
    ((80, 33, 341, 372), (80, 465, 341, 391)),
    ((491, 32, 340, 374), (499, 465, 343, 393)),
    ((900, 33, 378, 376), (899, 468, 378, 389)),
    ((1339, 35, 345, 386), (1336, 465, 347, 396)),
)
PLAYER_FRAME_RECTS = {
    "right": ((197, 48, 203, 191), (427, 48, 202, 191)),
    "left": ((198, 285, 203, 184), (429, 285, 205, 184)),
    "down": ((207, 523, 181, 202), (448, 523, 181, 202)),
    "up": ((201, 777, 190, 179), (441, 778, 188, 177)),
}
PLAYER_DIRECTIONS = {0: "right", 90: "up", 180: "left", 270: "down"}
STONE_WALL_TIERS = (
    ((126, 87, 58), (61, 42, 30), (195, 151, 106), (83, 56, 38)),
    ((143, 119, 87), (68, 57, 43), (210, 187, 145), (94, 77, 56)),
    ((169, 153, 123), (82, 72, 55), (232, 217, 184), (112, 98, 73)),
)
HUD_HEIGHT = 36
Color = tuple[int, int, int] | tuple[int, int, int, int]


class Display:
    """Prepare assets and draw game screens on a resizable display."""
    def __init__(self, width: int, height: int, tile_size: int) -> None:
        """Create drawing surfaces, fonts, and sprites at the tile size."""
        self.width = width
        self.height = height + HUD_HEIGHT
        self.tile_size = tile_size
        self.logical_size = (width, self.height)
        desktop_sizes = pygame.display.get_desktop_sizes()
        self.window_size = (
            desktop_sizes[0] if desktop_sizes else (width * 5, height * 5)
        )
        self.screen = pygame.display.set_mode(
            self.window_size,
            pygame.RESIZABLE,
        )
        self.canvas = pygame.Surface(self.logical_size, pygame.SRCALPHA)
        self.scaled_canvas: pygame.Surface | None = None
        self.scaled_canvas_size: Position | None = None
        self.maze_surface: pygame.Surface | None = None
        self.cached_maze: MazeGrid | None = None
        self.font = pygame.font.SysFont("arial", 36)
        self.small_font = pygame.font.SysFont("arial", 24)
        self.large_font = pygame.font.SysFont("arial", 64)
        self.menu_title_font = pygame.font.SysFont("georgia", 64, bold=True)
        self.menu_button_font = pygame.font.SysFont("georgia", 34, bold=True)
        self.menu_text_font = pygame.font.SysFont("georgia", 25, bold=True)
        self.menu_hint_font = pygame.font.SysFont("georgia", 18, bold=True)
        self.mouth_progress = 0.0
        self.mouth_direction = 1
        self.player_frames = self._load_player_frames(tile_size)
        self.ghost_frames = self._load_ghost_frames(tile_size)
        self.backgrounds = {
            "menu": self._load_background("empty background.png"),
            "game": self._load_background("game_background.png"),
        }
        self.scaled_backgrounds = {name: None
                                   for name in self.backgrounds}
        self.background_window_sizes = {name: None
                                        for name in self.backgrounds}
        self.active_background = "menu"
        self.background = pygame.transform.scale(
            self.backgrounds[self.active_background], self.window_size
        )

    def resize(self, width: int, height: int) -> None:
        """Resize the window and background while keeping logical geometry."""
        width = max(320, width)
        height = max(240, height)
        self.window_size = (width, height)
        self.screen = pygame.display.set_mode(
            self.window_size,
            pygame.RESIZABLE,
        )
        self.background = pygame.transform.scale(
            self.backgrounds[self.active_background], self.window_size
        )

    def present(self) -> None:
        """Scale and center the canvas over the background, then display it."""
        logical_width, logical_height = self.logical_size
        window_width, window_height = self.screen.get_size()
        self.screen.blit(self.background, (0, 0))

        scale = min(
            window_width / logical_width,
            window_height / logical_height,
        )
        scaled_size = (
            max(1, int(logical_width * scale)),
            max(1, int(logical_height * scale)),
        )
        if (self.scaled_canvas is None
                or self.scaled_canvas_size != scaled_size):
            self.scaled_canvas = pygame.Surface(scaled_size, pygame.SRCALPHA)
            self.scaled_canvas_size = scaled_size
        pygame.transform.scale(
            self.canvas, scaled_size, self.scaled_canvas
        )
        left = (window_width - scaled_size[0]) // 2
        top = (window_height - scaled_size[1]) // 2
        self.screen.blit(self.scaled_canvas, (left, top))
        pygame.display.flip()

    def set_logical_size(
        self, width: int, height: int, tile_size: int,
    ) -> None:
        """Resize the game canvas and rebuild size-dependent assets."""
        self.width = width
        self.height = height + HUD_HEIGHT
        self.tile_size = tile_size
        self.logical_size = (width, self.height)
        self.canvas = pygame.Surface(self.logical_size, pygame.SRCALPHA)
        self.scaled_canvas = None
        self.scaled_canvas_size = None
        self.maze_surface = None
        self.cached_maze = None
        self.player_frames = self._load_player_frames(tile_size)
        self.ghost_frames = self._load_ghost_frames(tile_size)

    def _load_player_frames(
        self, tile_size: int,
    ) -> dict[str, list[pygame.Surface]]:
        """Crop and scale directional player poses from the sprite sheet.

        Return frames indexed by direction; reject out-of-bounds crops.
        """
        path = IMAGES_DIR / "character movement.png"
        try:
            sheet = pygame.image.load(str(path)).convert_alpha()
        except (pygame.error, OSError) as exc:
            raise OSError(f"Could not load player animation sheet: \
{path}") from exc

        sprite_size = max(1, int(tile_size * 0.9))
        frames: dict[str, list[pygame.Surface]] = {}
        for direction, rectangles in PLAYER_FRAME_RECTS.items():
            frames[direction] = []
            for bounds in rectangles:
                rect = pygame.Rect(bounds)
                if not sheet.get_rect().contains(rect):
                    raise ValueError(
                        f"Player frame {direction} "
                        f"is outside animation sheet: {rect}"
                    )
                cropped = sheet.subsurface(rect).copy()
                scale = min(
                    sprite_size / cropped.get_width(),
                    sprite_size / cropped.get_height(),
                )
                scaled_size = (
                    max(1, round(cropped.get_width() * scale)),
                    max(1, round(cropped.get_height() * scale)),
                )
                scaled = pygame.transform.scale(cropped, scaled_size)
                frame = pygame.Surface(
                    (sprite_size, sprite_size), pygame.SRCALPHA
                )
                frame.blit(
                    scaled, scaled.get_rect(center=(sprite_size // 2,) * 2)
                )
                frames[direction].append(frame)
        return frames

    def _load_ghost_frames(
        self, tile_size: int,
    ) -> tuple[tuple[pygame.Surface, ...], ...]:
        """Load normal and frightened frames for each ghost appearance."""
        path = IMAGES_DIR / "Titan and Human Chibi Forms.png"
        try:
            sheet = pygame.image.load(str(path)).convert_alpha()
        except (pygame.error, OSError) as exc:
            raise OSError(
                f"Could not load ghost character sheet: {path}"
            ) from exc

        sprite_size = max(1, int(tile_size * 0.95))
        frames = []
        for normal_bounds, frightened_bounds in GHOST_FRAME_RECTS:
            forms = []
            for bounds in (normal_bounds, frightened_bounds):
                rect = pygame.Rect(bounds)
                if not sheet.get_rect().contains(rect):
                    raise ValueError(
                        f"Ghost frame is outside character sheet: {rect}"
                    )
                cropped = sheet.subsurface(rect).copy()
                scale = min(
                    sprite_size / cropped.get_width(),
                    sprite_size / cropped.get_height(),
                )
                scaled_size = (
                    max(1, round(cropped.get_width() * scale)),
                    max(1, round(cropped.get_height() * scale)),
                )
                scaled = pygame.transform.scale(cropped, scaled_size)
                frame = pygame.Surface(
                    (sprite_size, sprite_size), pygame.SRCALPHA
                )
                frame.blit(
                    scaled, scaled.get_rect(center=(sprite_size // 2,) * 2)
                )
                forms.append(frame)
            frames.append(tuple(forms))
        return tuple(frames)

    def _load_background(self, name: str) -> pygame.Surface:
        """Load an opaque background image or report its failing path."""
        path = IMAGES_DIR / name
        try:
            return pygame.image.load(str(path)).convert()
        except (pygame.error, OSError) as exc:
            raise OSError(f"Could not load background image: {path}") from exc

    def draw_maze(self, maze: MazeGrid) -> None:
        """Draw the cached maze image, rebuilding it when the maze changes."""
        if self.maze_surface is None or maze != self.cached_maze:
            self.maze_surface = pygame.Surface(
                self.logical_size, pygame.SRCALPHA
            )
            self._render_maze(maze, self.maze_surface)
            self.cached_maze = [row[:] for row in maze]
        self.canvas.blit(self.maze_surface, (0, 0))

    def _render_maze(self, maze: MazeGrid, surface: pygame.Surface) -> None:
        """Draw solid cells and shared corridor walls onto a surface."""
        rows = len(maze)
        cols = len(maze[0]) if rows else 0
        for y in range(rows):
            for x in range(cols):
                walls = maze[y][x]
                left = x * self.tile_size
                top = y * self.tile_size + HUD_HEIGHT
                tier = self._wall_tier(x, y, cols, rows)
                if walls == 15:
                    pygame.draw.rect(
                        surface,
                        STONE_WALL_TIERS[tier][0],
                        pygame.Rect(left, top, self.tile_size, self.tile_size),
                    )
                if walls & 1 or (y > 0 and maze[y - 1][x] & 4):
                    self._draw_stone_wall(
                        surface,
                        (left, top),
                        (left + self.tile_size, top),
                        tier,
                    )
                if walls & 8 or (x > 0 and maze[y][x - 1] & 2):
                    self._draw_stone_wall(
                        surface,
                        (left, top),
                        (left, top + self.tile_size),
                        tier,
                    )
                if x == cols - 1 and walls & 2:
                    self._draw_stone_wall(
                        surface,
                        (left + self.tile_size, top),
                        (left + self.tile_size, top + self.tile_size),
                        tier,
                    )
                if y == rows - 1 and walls & 4:
                    self._draw_stone_wall(
                        surface,
                        (left, top + self.tile_size),
                        (left + self.tile_size, top + self.tile_size),
                        tier,
                    )

    def _wall_tier(self, x: int, y: int, cols: int, rows: int) -> int:
        """Choose an outer, middle, or inner palette from edge distance."""
        depth = min(x, y, cols - 1 - x, rows - 1 - y)
        max_depth = max(1, min(cols, rows) // 2)
        if depth * 3 < max_depth:
            return 0
        if depth * 3 < max_depth * 2:
            return 1
        return 2

    def _draw_stone_wall(
        self, surface: pygame.Surface, start: Position, end: Position,
        tier: int,
    ) -> None:
        """Draw a wall segment with shadows, highlights, and mortar."""
        base, shadow, highlight, mortar = STONE_WALL_TIERS[tier]
        thickness = max(6, self.tile_size // (4 + tier))
        horizontal = start[1] == end[1]
        highlight_shift = max(1, thickness // 3)
        highlight_offset = (0, -highlight_shift) if horizontal else (
            -highlight_shift, 0
        )
        highlight_start = (
            start[0] + highlight_offset[0],
            start[1] + highlight_offset[1],
        )
        highlight_end = (
            end[0] + highlight_offset[0],
            end[1] + highlight_offset[1],
        )
        if horizontal:
            pygame.draw.line(
                surface,
                shadow,
                (start[0], start[1] + thickness // 2 + 1),
                (end[0], end[1] + thickness // 2 + 1),
                thickness + 2,
            )
        else:
            pygame.draw.line(
                surface,
                shadow,
                (start[0] + thickness // 2 + 1, start[1]),
                (end[0] + thickness // 2 + 1, end[1]),
                thickness + 2,
            )
        pygame.draw.line(surface, base, start, end, thickness)
        pygame.draw.line(
            surface,
            highlight,
            highlight_start,
            highlight_end,
            max(1, thickness // 4),
        )

        midpoint = (
            (start[0] + end[0]) // 2,
            (start[1] + end[1]) // 2,
        )
        if horizontal:
            joint_start = (midpoint[0], midpoint[1] - thickness // 2 + 1)
            joint_end = (midpoint[0], midpoint[1] + thickness // 2 - 1)
        else:
            joint_start = (midpoint[0] - thickness // 2 + 1, midpoint[1])
            joint_end = (midpoint[0] + thickness // 2 - 1, midpoint[1])
        pygame.draw.line(
            surface, mortar, joint_start, joint_end, max(1, thickness // 8)
        )

        if tier == 0:
            for fraction in (0.25, 0.75):
                position = (
                    int(start[0] + (end[0] - start[0]) * fraction),
                    int(start[1] + (end[1] - start[1]) * fraction),
                )
                merlon_size = max(3, thickness // 3)
                if horizontal:
                    merlon = pygame.Rect(
                        position[0] - merlon_size // 2,
                        position[1] - thickness // 2,
                        merlon_size,
                        thickness,
                    )
                else:
                    merlon = pygame.Rect(
                        position[0] - thickness // 2,
                        position[1] - merlon_size // 2,
                        thickness,
                        merlon_size,
                    )
                pygame.draw.rect(surface, highlight, merlon)
                pygame.draw.rect(surface, base, merlon.inflate(-2, -2))

    def _draw_stone_block(
        self, surface: pygame.Surface, left: int, top: int, tier: int,
    ) -> None:
        """Draw a filled maze cell using the selected stone palette."""
        base, shadow, highlight, mortar = STONE_WALL_TIERS[tier]
        block = pygame.Rect(left, top, self.tile_size, self.tile_size)
        inset = max(2, self.tile_size // 10)
        pygame.draw.rect(surface, shadow, block)
        pygame.draw.rect(surface, base, block.inflate(-inset * 2, -inset * 2))
        pygame.draw.line(
            surface,
            highlight,
            (left + inset, top + inset),
            (left + self.tile_size - inset, top + inset),
            max(1, inset // 2),
        )
        pygame.draw.line(
            surface,
            mortar,
            (left + self.tile_size // 2, top + inset),
            (left + self.tile_size // 2, top + self.tile_size - inset),
            max(1, inset // 3),
        )

    def _tile_center(self, position: Position) -> Position:
        """Convert a grid position to canvas pixels below the HUD."""
        x, y = position
        return (
            x * self.tile_size + self.tile_size // 2,
            y * self.tile_size + HUD_HEIGHT + self.tile_size // 2,
        )

    def draw_pacgums(self, positions: Iterable[Position]) -> None:
        """Draw a small dot at each remaining normal-pellet position."""
        radius = max(2, self.tile_size // 10)
        for position in positions:
            pygame.draw.circle(
                self.canvas, PACGUM, self._tile_center(position), radius
            )

    def draw_super_pacgums(self, positions: Iterable[Position]) -> None:
        """Draw a highlighted large dot at each power-pellet position."""
        radius = max(4, self.tile_size // 5)
        for position in positions:
            center = self._tile_center(position)
            pygame.draw.circle(self.canvas, SUPER_PACGUM, center, radius)
            pygame.draw.circle(self.canvas, WHITE, center, max(2, radius // 2))

    def draw_ghosts(
        self, ghosts: Sequence[Ghost], frightened: bool = False,
    ) -> None:
        """Draw active ghosts at fractional positions in the chosen form."""
        for index, ghost in enumerate(ghosts):
            if not ghost.active:
                continue
            center_x = round(
                ghost.render_x * self.tile_size + self.tile_size // 2)
            center_y = round(
                ghost.render_y * self.tile_size
                + HUD_HEIGHT
                + self.tile_size // 2
            )
            frame = self.ghost_frames[index % len(self.ghost_frames)][
                int(frightened)
            ]
            self.canvas.blit(
                frame, frame.get_rect(center=(center_x, center_y))
            )

    def draw_player(self, player: Player) -> None:
        """Advance the pose animation and draw the player facing movement."""
        self.mouth_progress += 0.15 * self.mouth_direction
        if self.mouth_progress > 1.0:
            self.mouth_progress = 1.0
            self.mouth_direction = -1
        elif self.mouth_progress < 0.0:
            self.mouth_progress = 0.0
            self.mouth_direction = 1

        direction = PLAYER_DIRECTIONS.get(player.angle)
        if direction is None:
            raise ValueError(f"Unsupported player direction angle: "
                             f"{player.angle}")
        frame_index = int(self.mouth_progress >= 0.5)
        frame = self.player_frames[direction][frame_index]
        rect = frame.get_rect(center=(
            int(player.render_x * self.tile_size + self.tile_size // 2),
            int(
                player.render_y * self.tile_size
                + HUD_HEIGHT
                + self.tile_size // 2
            ),
        ))
        self.canvas.blit(frame, rect)

    def draw_hud(self, text: str) -> None:
        """Draw evenly spaced statistics from a double-space-separated line."""
        pygame.draw.rect(
            self.canvas,
            (42, 28, 26, 242),
            (0, 0, self.width, HUD_HEIGHT),
        )
        pygame.draw.line(
            self.canvas, (224, 166, 96), (0, 1), (self.width, 1), 2
        )
        pygame.draw.line(
            self.canvas, (137, 86, 59), (0, HUD_HEIGHT - 2),
            (self.width, HUD_HEIGHT - 2), 2
        )
        stats = text.split("  ")
        center_y = HUD_HEIGHT // 2
        for index, stat in enumerate(stats):
            center_x = round(self.width * (index + 0.5) / len(stats))
            self.draw_menu_text(
                stat.upper(),
                center_x,
                center_y,
                self.menu_hint_font,
                (255, 222, 177),
            )
            if index < len(stats) - 1:
                separator_x = round(self.width * (index + 1) / len(stats))
                pygame.draw.line(
                    self.canvas,
                    (190, 130, 77, 180),
                    (separator_x, 8),
                    (separator_x, HUD_HEIGHT - 8),
                    1,
                )

    def draw_menu_title(self, title: str, subtitle: str) -> None:
        """Draw a centered title, shadow, divider, and subtitle."""
        title_image = self.menu_title_font.render(title, True, (255, 216, 154))
        title_rect = title_image.get_rect(
            center=(self.width // 2, int(self.height * 0.29))
        )
        shadow = self.menu_title_font.render(title, True, (34, 20, 18))
        self.canvas.blit(shadow, title_rect.move(3, 4))
        self.canvas.blit(title_image, title_rect)
        pygame.draw.line(
            self.canvas,
            (229, 163, 83, 230),
            (self.width // 2 - self.width // 7, int(self.height * 0.345)),
            (self.width // 2 + self.width // 7, int(self.height * 0.345)),
            2,
        )
        subtitle_image = self.menu_hint_font.render(
            subtitle.upper(), True, (250, 220, 180)
        )
        self.canvas.blit(
            subtitle_image,
            subtitle_image.get_rect(
                center=(self.width // 2, int(self.height * 0.375))
            ),
        )

    def draw_menu_panel(self, rect: pygame.Rect) -> None:
        """Draw a rounded panel with a shadow and inset border."""
        rect = pygame.Rect(rect)
        pygame.draw.rect(
            self.canvas,
            (24, 19, 21, 220),
            rect.move(0, 5),
            border_radius=10,
        )
        pygame.draw.rect(
            self.canvas, (74, 44, 35, 228), rect, border_radius=10
        )
        pygame.draw.rect(
            self.canvas, (207, 151, 92, 238), rect, 3, border_radius=10
        )
        inner = rect.inflate(-10, -10)
        pygame.draw.rect(
            self.canvas, (35, 26, 27, 170), inner, 1, border_radius=7
        )
        pygame.draw.line(
            self.canvas,
            (255, 213, 154, 190),
            (inner.left + 18, inner.top + 2),
            (inner.right - 18, inner.top + 2),
            1,
        )

    def draw_menu_text(
        self, text: str, x: int, y: int, font: pygame.font.Font | None = None,
        color: Color = (239, 216, 187), center: bool = True,
    ) -> pygame.Rect:
        """Draw shadowed text at a center or top-left anchor.

        Return the rectangle occupied by the foreground text.
        """
        font = font or self.menu_text_font
        image = font.render(text, True, color)
        rect = image.get_rect()
        if center:
            rect.center = (x, y)
        else:
            rect.topleft = (x, y)
        shadow = font.render(text, True, (22, 16, 17))
        self.canvas.blit(shadow, rect.move(2, 2))
        self.canvas.blit(image, rect)
        return rect

    def draw_menu_button(
        self, text: str, center_y: int, selected: bool = False,
    ) -> None:
        """Draw a labeled menu button, highlighting it when selected."""
        width = int(self.width * 0.58)
        height = max(42, int(self.height * 0.075))
        rect = pygame.Rect(
            (self.width - width) // 2,
            center_y - height // 2,
            width,
            height,
        )
        border = (255, 178, 83, 245) if selected else (157, 111, 78, 230)
        fill = (48, 29, 27, 232) if selected else (39, 29, 29, 220)
        text_color = (255, 224, 185) if selected else (222, 197, 171)

        if selected:
            pygame.draw.rect(
                self.canvas,
                (246, 139, 57, 55),
                rect.inflate(16, 14),
                border_radius=10,
            )
        pygame.draw.rect(
            self.canvas,
            (26, 19, 20, 225),
            rect.move(0, 4),
            border_radius=8,
        )
        pygame.draw.rect(self.canvas, border, rect, 3, border_radius=8)
        inner = rect.inflate(-8, -8)
        pygame.draw.rect(self.canvas, fill, inner, border_radius=5)
        pygame.draw.line(
            self.canvas,
            (255, 218, 164, 170) if selected else (202, 158, 118, 130),
            (inner.left + 12, inner.top + 2),
            (inner.right - 12, inner.top + 2),
            1,
        )

        crest_x = rect.left + int(height * 0.48)
        crest_y = rect.centery
        pygame.draw.polygon(
            self.canvas,
            border,
            (
                (crest_x, crest_y - height // 3),
                (crest_x + height // 4, crest_y - height // 6),
                (crest_x + height // 5, crest_y + height // 4),
                (crest_x, crest_y + height // 3),
                (crest_x - height // 5, crest_y + height // 4),
                (crest_x - height // 4, crest_y - height // 6),
            ),
        )
        for offset in (-1, 0, 1):
            pygame.draw.line(
                self.canvas,
                (43, 30, 29),
                (crest_x + offset * 4, crest_y - height // 5),
                (crest_x + offset * 5 + height // 7, crest_y + height // 5),
                2,
            )

        label = self.menu_button_font.render(text.upper(), True, text_color)
        shadow = self.menu_button_font.render(text.upper(), True, (18, 14, 15))
        label_rect = label.get_rect(center=(rect.centerx + 12, rect.centery))
        self.canvas.blit(shadow, label_rect.move(2, 2))
        self.canvas.blit(label, label_rect)

    def draw_text(
        self, text: str, y: int, font: pygame.font.Font | None = None,
        color: Color = WHITE, center: bool = True,
    ) -> pygame.Rect:
        """Draw text at the requested height and return its rectangle."""
        font = font or self.font
        label = font.render(text, True, color)
        rect = label.get_rect(center=(self.width // 2, y)
                              ) if center else label.get_rect(topleft=(40, y))
        self.canvas.blit(label, rect)
        return rect

    def clear(self, background: str = "menu") -> None:
        """Clear the canvas to transparency and select its background."""
        if background != self.active_background:
            self.active_background = background
            self.background = pygame.transform.scale(
                self.backgrounds[background], self.screen.get_size()
            )
        self.canvas.fill((0, 0, 0, 0))
