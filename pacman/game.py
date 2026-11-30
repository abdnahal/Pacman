import math
from pathlib import Path
import pygame
from .config import GameConfig
from .display import Display
from .highscores import HighScoreStore
from .maze import load_maze, MazeError
from .player import Player
from .level import Level
from .ghost import Ghost, GreedyGhost
from .types import MazeGrid, Position


SOUNDS_DIR = Path(__file__).resolve().parent.parent / "sounds"
STATE_MENU = "menu"
STATE_GAME = "game"
STATE_HIGHSCORES = "highscores"
STATE_INSTRUCTIONS = "instructions"
STATE_PAUSE = "pause"
STATE_NAME = "name"
MENU_ITEMS = ("Start Game", "View Highscores", "Instructions", "Exit")
PAUSE_ITEMS = ("Resume", "Return to Main Menu")
PLAYER_SECONDS_PER_TILE = 0.22
GHOST_SECONDS_PER_TILE = 0.30
CHEAT_SPEED_MULTIPLIER = 2.0
CHEAT_KEYS = frozenset((pygame.K_F1, pygame.K_F2, pygame.K_F3,
                        pygame.K_F4, pygame.K_F5, pygame.K_F6))


class Game:
    """Coordinate screens, input, movement, scoring, and level progression."""
    def __init__(self, config: GameConfig, warnings: list[str]) -> None:
        """Initialize the application in the menu without loading a level."""
        pygame.init()
        pygame.key.set_repeat(400, 50)
        pygame.display.set_caption("Pac-Man")

        self.config = config
        self.warnings = warnings
        self.audio_enabled = True
        try:
            if pygame.mixer.get_init() is None:
                pygame.mixer.init()
        except pygame.error as exc:
            self.audio_enabled = False
            self.warnings.insert(0, f"Audio disabled: {exc}")
        self.music_track: str | None = None
        self.move_sound: pygame.mixer.Sound | None = None
        self.select_sound: pygame.mixer.Sound | None = None
        if self.audio_enabled:
            self.move_sound = pygame.mixer.Sound(str(
                SOUNDS_DIR / "menu_move.wav"))
            self.select_sound = pygame.mixer.Sound(str(
                SOUNDS_DIR / "menu_select.wav"))
            self.move_sound.set_volume(0.7)
            self.select_sound.set_volume(0.7)
        self.clock = pygame.time.Clock()
        self.running = True
        self.state = STATE_MENU
        self.level_index = 0
        self.score = 0
        self.lives = config["lives"]
        self.level_time_remaining: float = config["level_max_time"]
        self.menu_selection = 0
        self.pause_selection = 0
        self.name = ""
        self.result = ""
        self.error_message = ""
        self.cheat_invincible = False
        self.cheat_ghosts_frozen = False
        self.cheat_fast = False
        self.cheat_keys_down: set[int] = set()
        self.highscores = HighScoreStore(config["highscore_filename"])

        self.ghosts: list[Ghost] = []
        self.ghost_move_interval = GHOST_SECONDS_PER_TILE
        self.frightened_remaining = 0.0
        self.player_invulnerable_remaining = 0.0
        level = config["levels"][0]
        self.tile_size = min(80, max(24,
                                     1000 // level["width"],
                                     700 // level["height"]))
        self.display = Display(
            level["width"] * self.tile_size,
            level["height"] * self.tile_size,
            self.tile_size,
        )
        self.maze: MazeGrid | None = None
        self.level: Level | None = None
        self.player: Player | None = None

    def start_game(self) -> None:
        """Reset the run and enter gameplay after loading the first level."""
        self.level_index = 0
        self.score = 0
        self.lives = self.config["lives"]
        self.cheat_invincible = False
        self.cheat_ghosts_frozen = False
        self.cheat_fast = False
        self.cheat_keys_down.clear()
        self.frightened_remaining = 0.0
        self.player_invulnerable_remaining = 0.0
        if self.load_level():
            self._collect_player_item()
            self.state = STATE_GAME

    def load_level(self) -> bool:
        """Create the current maze, actors, display sizing, and countdown.

        Return False and show a menu error if maze preparation fails.
        """
        level = self.config["levels"][self.level_index]
        try:
            maze, entry, _ = load_maze(
                level["width"], level["height"], level["seed"]
            )
            self.level = Level(maze)
            self.ghosts = [Ghost(spawn) if i % 2 == 0 else GreedyGhost(spawn)
                           for i, spawn in enumerate(self.level.ghost_spawn)]
            self.player = Player(*self.level.player_spawn,
                                 self.tile_size / PLAYER_SECONDS_PER_TILE,
                                 maze, self.level)
        except MazeError as exc:
            self.error_message = str(exc)
            self.state = STATE_MENU
            return False
        self.maze = maze
        self.tile_size = min(
            80,
            max(
                24,
                1000 // level["width"],
                700 // level["height"],
            ),
        )
        self.display.set_logical_size(
            level["width"] * self.tile_size,
            level["height"] * self.tile_size,
            self.tile_size,
        )
        self._apply_player_speed()
        self.error_message = ""
        self.level_time_remaining = self.config["level_max_time"]
        return True

    def _apply_player_speed(self) -> None:
        """Apply the speed toggle without compounding the multiplier."""
        assert self.player is not None
        multiplier = CHEAT_SPEED_MULTIPLIER if self.cheat_fast else 1.0
        self.player.move_speed = (
            self.tile_size / PLAYER_SECONDS_PER_TILE * multiplier
        )

    def handle_cheat(self, key: int) -> None:
        """Apply one evaluation action per key press during gameplay."""
        if (not self.config["cheat_mode"] or self.state != STATE_GAME
                or key not in CHEAT_KEYS or key in self.cheat_keys_down):
            return
        self.cheat_keys_down.add(key)
        if key == pygame.K_F1:
            self.cheat_invincible = not self.cheat_invincible
        elif key == pygame.K_F2:
            self._complete_level()
        elif key == pygame.K_F3:
            self.cheat_ghosts_frozen = not self.cheat_ghosts_frozen
        elif key == pygame.K_F4:
            self.lives += 1
        elif key == pygame.K_F5:
            self.cheat_fast = not self.cheat_fast
            self._apply_player_speed()
        elif key == pygame.K_F6:
            self.end_game("LOSE")

    def _collect_player_item(self,
                             position: Position | None = None) -> None:
        """Collect at the player grid position and apply score or power."""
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

    def _player_distances(self) -> dict[Position, int]:
        """Compute shortest corridor distances from the player with BFS."""
        assert self.level is not None
        assert self.player is not None
        start = (self.player.grid_x, self.player.grid_y)
        distances = {start: 0}
        queue = [start]
        for position in queue:
            for neighbor in self.level.neighbors(position):
                if neighbor not in distances:
                    distances[neighbor] = distances[position] + 1
                    queue.append(neighbor)
        return distances

    def _update_ghosts(self, elapsed: float) -> None:
        """Advance ghost movement and respawn delays by elapsed seconds.

        Share one distance map and consume leftover time across cell moves.
        Skip movement and respawn timers while the freeze cheat is active.
        """
        assert self.level is not None
        if self.cheat_ghosts_frozen:
            return
        distances = self._player_distances()
        for ghost in self.ghosts:
            remaining = ghost.update(elapsed)
            while ghost.active and not ghost.moving:
                next_cell = ghost.choose_next_cell(
                    self.level,
                    distances,
                    self.frightened_remaining > 0,
                )
                if next_cell is None:
                    break
                ghost.move_to(next_cell, self.ghost_move_interval)
                remaining = ghost.update(remaining)
                if remaining <= 0.0:
                    break

    def _handle_ghost_collisions(self) -> None:
        """Resolve nearby ghosts using fractional positions.

        Award points for edible ghosts or remove one unprotected life.
        After damage, reset actors and grant brief player invulnerability.
        """
        assert self.level is not None
        assert self.player is not None
        for ghost in self.ghosts:
            if not ghost.active:
                continue
            dx = ghost.render_x - self.player.render_x
            dy = ghost.render_y - self.player.render_y
            if dx * dx + dy * dy > 0.6 * 0.6:
                continue
            if self.frightened_remaining > 0:
                self.score += self.config["points_per_ghost"]
                ghost.respawn(2.0)
                continue
            if self.cheat_invincible or self.player_invulnerable_remaining > 0:
                continue

            self.lives -= 1
            self.player.grid_x, self.player.grid_y = self.level.player_spawn
            self.player.render_x = float(self.player.grid_x)
            self.player.render_y = float(self.player.grid_y)
            self.player.current_direction = None
            self.player.requested_direction = None
            self.player.movement_progress = 0.0
            self.player_invulnerable_remaining = 1.5
            for reset_ghost in self.ghosts:
                reset_ghost.reset()
            break

    def _complete_level(self) -> None:
        """Keep score and lives when advancing, or declare final victory."""
        if self.level_index + 1 < len(self.config["levels"]):
            self.level_index += 1
            if self.load_level():
                self._collect_player_item()
            return
        self.end_game("WIN")

    def end_game(self, result: str) -> None:
        """Record the outcome and switch to final-score name entry."""
        self.result = result
        self.name = ""
        self.state = STATE_NAME

    def play_ui_sound(self, sound: pygame.mixer.Sound | None) -> None:
        """Play a menu sound when audio initialization supplied one."""
        if sound is not None:
            sound.play()

    def update_music(self) -> None:
        """Switch between gameplay and menu music only when necessary."""
        if not self.audio_enabled:
            return
        track = ("ingame_music.ogg" if self.state == STATE_GAME
                 else "background_music.ogg")
        if track == self.music_track:
            return
        path = SOUNDS_DIR / track
        pygame.mixer.music.load(str(path))
        pygame.mixer.music.set_volume(0.45)
        pygame.mixer.music.play(-1)
        self.music_track = track

    def handle_menu(self, event: pygame.event.Event) -> None:
        """Navigate or activate main-menu options on key presses."""
        if event.type != pygame.KEYDOWN:
            return
        if event.key in (pygame.K_UP, pygame.K_w):
            self.menu_selection = (self.menu_selection - 1) % len(MENU_ITEMS)
            self.play_ui_sound(self.move_sound)
        elif event.key in (pygame.K_DOWN, pygame.K_s):
            self.menu_selection = (self.menu_selection + 1) % len(MENU_ITEMS)
            self.play_ui_sound(self.move_sound)
        elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
            self.play_ui_sound(self.select_sound)
            if self.menu_selection == 0:
                self.start_game()
            elif self.menu_selection == 1:
                self.state = STATE_HIGHSCORES
            elif self.menu_selection == 2:
                self.state = STATE_INSTRUCTIONS
            else:
                self.running = False
        elif event.key == pygame.K_ESCAPE:
            self.running = False

    def handle_game(self, event: pygame.event.Event) -> None:
        """Route gameplay keys to movement, pause, and evaluation cheats."""
        assert self.player is not None
        if event.type == pygame.KEYDOWN:
            self.player.set_direction(event.key)
            if event.key == pygame.K_ESCAPE:
                self.pause_selection = 0
                self.state = STATE_PAUSE
            self.handle_cheat(event.key)

    def handle_pause(self, event: pygame.event.Event) -> None:
        """Navigate the pause menu, resume, or return to the main menu."""
        if event.type != pygame.KEYDOWN:
            return
        if event.key == pygame.K_ESCAPE:
            self.state = STATE_GAME
        elif event.key in (pygame.K_UP, pygame.K_w):
            self.pause_selection = ((self.pause_selection - 1
                                     ) % len(PAUSE_ITEMS))
            self.play_ui_sound(self.move_sound)
        elif event.key in (pygame.K_DOWN, pygame.K_s):
            self.pause_selection = ((self.pause_selection + 1
                                     ) % len(PAUSE_ITEMS))
            self.play_ui_sound(self.move_sound)
        elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
            self.play_ui_sound(self.select_sound)
            if self.pause_selection == 0:
                self.state = STATE_GAME
            else:
                self.state = STATE_MENU
                self.menu_selection = 0

    def handle_name(self, event: pygame.event.Event) -> None:
        """Edit the score name and save a nonempty name on Enter."""
        if event.type != pygame.KEYDOWN:
            return
        if event.key == pygame.K_RETURN:
            self.play_ui_sound(self.select_sound)
            name = self.name.strip()
            self.error_message = ""
            if name and not self.highscores.add(name, self.score):
                self.error_message = (
                    "Could not save your score. Check the score file."
                )
            self.state = STATE_MENU
        elif event.key == pygame.K_BACKSPACE:
            self.name = self.name[:-1]
        elif (event.unicode.isascii()
              and event.unicode.isalnum()) or event.unicode == " ":
            if len(self.name) < 10:
                self.name += event.unicode

    def draw_menu(self) -> None:
        """Draw menu options and configuration or loading messages."""
        self.display.clear()
        self.display.draw_menu_title("PAC-MAN", "Defend the walls")
        first_button_y = int(self.display.height * 0.47)
        button_spacing = int(self.display.height * 0.095)
        for index, item in enumerate(MENU_ITEMS):
            self.display.draw_menu_button(
                item,
                first_button_y + index * button_spacing,
                selected=index == self.menu_selection,
            )
        self.display.draw_menu_text(
            "UP/DOWN: SELECT     ENTER: CONFIRM",
            self.display.width // 2,
            int(self.display.height * 0.84),
            self.display.menu_hint_font,
            (255, 225, 190),
        )
        if self.error_message:
            self.display.draw_menu_text(
                self.error_message,
                self.display.width // 2,
                self.display.height - 70,
                self.display.menu_hint_font,
            )
        for warning in self.warnings[:2]:
            self.display.draw_menu_text(
                warning,
                self.display.width // 2,
                self.display.height - 40,
                self.display.menu_hint_font,
            )

    def draw_highscores(self) -> None:
        """Draw the top ten saved scores or an empty-board message."""
        self.display.clear()
        self.display.draw_menu_title("HIGHSCORES", "Top ten survivors")
        panel = pygame.Rect(
            int(self.display.width * 0.14),
            int(self.display.height * 0.41),
            int(self.display.width * 0.72),
            int(self.display.height * 0.44),
        )
        self.display.draw_menu_panel(panel)
        scores = self.highscores.load()
        if not scores:
            self.display.draw_menu_text(
                "NO SCORES YET",
                self.display.width // 2,
                panel.centery,
                self.display.menu_button_font,
            )
        else:
            first_row_y = panel.top + int(panel.height * 0.12)
            row_spacing = int(panel.height * 0.085)
            for index, item in enumerate(scores[:10], start=1):
                row_y = first_row_y + (index - 1) * row_spacing
                self.display.draw_menu_text(
                    f"{index:02}",
                    panel.left + int(panel.width * 0.12),
                    row_y,
                    color=(255, 184, 96),
                )
                self.display.draw_menu_text(
                    item["name"].upper(),
                    panel.left + int(panel.width * 0.24),
                    row_y - self.display.menu_text_font.get_height() // 2,
                    center=False,
                )
                self.display.draw_menu_text(
                    f"{item['score']:,}",
                    panel.right - int(panel.width * 0.12),
                    row_y,
                    color=(255, 211, 145),
                )
                if index < min(len(scores), 10):
                    pygame.draw.line(
                        self.display.canvas,
                        (190, 135, 85, 100),
                        (panel.left + 28, row_y + row_spacing // 2),
                        (panel.right - 28, row_y + row_spacing // 2),
                        1,
                    )
        self.display.draw_menu_text(
            "ESC: RETURN",
            self.display.width // 2,
            int(self.display.height * 0.91),
            self.display.menu_hint_font,
            (255, 225, 190),
        )

    def draw_instructions(self) -> None:
        """Draw the controls and basic rules with a return hint."""
        self.display.clear()
        self.display.draw_menu_title("INSTRUCTIONS", "Know your mission")
        panel = pygame.Rect(
            int(self.display.width * 0.15),
            int(self.display.height * 0.43),
            int(self.display.width * 0.70),
            int(self.display.height * 0.37),
        )
        self.display.draw_menu_panel(panel)
        lines = (
            "Arrow keys: move Pac-Man",
            "Collect gums and super gums",
            "Avoid the ghosts and clear the maze",
            "Press ESC during a game to pause",
        )
        for index, line in enumerate(lines):
            self.display.draw_menu_text(
                line.upper(),
                self.display.width // 2,
                panel.top + int(panel.height * (0.18 + index * 0.2)),
            )
        self.display.draw_menu_text(
            "ESC: RETURN",
            self.display.width // 2,
            int(self.display.height * 0.87),
            self.display.menu_hint_font,
            (255, 225, 190),
        )

    def draw_pause(self) -> None:
        """Draw resume and main-menu options without advancing gameplay."""
        self.display.clear()
        self.display.draw_menu_title("PAUSED", "Take a breath, soldier")
        first_button_y = int(self.display.height * 0.48)
        button_spacing = int(self.display.height * 0.11)
        for index, item in enumerate(PAUSE_ITEMS):
            self.display.draw_menu_button(
                item,
                first_button_y + index * button_spacing,
                selected=index == self.pause_selection,
            )
        self.display.draw_menu_text(
            "ESC: RESUME",
            self.display.width // 2,
            int(self.display.height * 0.84),
            self.display.menu_hint_font,
            (255, 225, 190),
        )

    def draw_game(self) -> None:
        """Draw the maze, remaining items, actors, and gameplay statistics."""
        assert self.maze is not None
        assert self.level is not None
        assert self.player is not None
        self.display.clear("game")
        self.display.draw_maze(self.maze)
        self.display.draw_pacgums(self.level.pacgums)
        self.display.draw_super_pacgums(self.level.super_pacgums)
        self.display.draw_ghosts(
            self.ghosts,
            frightened=self.frightened_remaining > 0,
        )
        self.display.draw_player(self.player)
        self.display.draw_hud(
            f"Score: {self.score}  Lives: {self.lives}  "
            f"Level: {self.level_index + 1}  "
            f"Time: {math.ceil(self.level_time_remaining)}"
        )

    def draw_name(self) -> None:
        """Draw the final result, score, and player-name entry prompt."""
        self.display.clear()
        self.display.draw_menu_title(
            "VICTORY!" if self.result == "WIN" else "GAME OVER",
            ("Congratulations, soldier" if self.result == "WIN"
             else "The walls still stand"),
        )
        panel = pygame.Rect(
            int(self.display.width * 0.18),
            int(self.display.height * 0.44),
            int(self.display.width * 0.64),
            int(self.display.height * 0.31),
        )
        self.display.draw_menu_panel(panel)
        self.display.draw_menu_text(
            f"FINAL SCORE: {self.score:,}",
            self.display.width // 2,
            panel.top + int(panel.height * 0.22),
            self.display.menu_button_font,
            (255, 211, 145),
        )
        self.display.draw_menu_text(
            "ENTER NAME TO JOIN THE HIGH SCORES",
            self.display.width // 2,
            panel.top + int(panel.height * 0.48),
            self.display.menu_hint_font,
        )
        self.display.draw_menu_button(
            self.name + "_" if self.name else "ENTER NAME",
            panel.top + int(panel.height * 0.77),
            selected=True,
        )
        self.display.draw_menu_text(
            "ENTER: SAVE SCORE",
            self.display.width // 2,
            int(self.display.height * 0.84),
            self.display.menu_hint_font,
            (255, 225, 190),
        )

    def run(self) -> None:
        """Process input, update active gameplay, and present each frame.

        Use milliseconds for player motion and seconds for gameplay timers.
        Keep input and drawing active while gameplay is paused; quit on exit.
        """
        while self.running:
            frame_time = self.clock.tick(60)
            for event in pygame.event.get():
                if event.type == pygame.KEYUP:
                    self.cheat_keys_down.discard(event.key)
                elif event.type == pygame.WINDOWFOCUSLOST:
                    self.cheat_keys_down.clear()
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.VIDEORESIZE:
                    self.display.resize(event.w, event.h)
                elif self.state == STATE_MENU:
                    self.handle_menu(event)
                elif self.state == STATE_GAME:
                    self.handle_game(event)
                elif self.state == STATE_PAUSE:
                    self.handle_pause(event)
                elif self.state in (STATE_HIGHSCORES, STATE_INSTRUCTIONS):
                    if event.type == pygame.KEYDOWN and event.key == (
                                                            pygame.K_ESCAPE):
                        self.state = STATE_MENU
                elif self.state == STATE_NAME:
                    self.handle_name(event)

            self.update_music()

            if self.state == STATE_GAME:
                assert self.player is not None
                assert self.level is not None
                self.level_time_remaining = max(
                    0, self.level_time_remaining - frame_time / 1000
                )
                if self.level_time_remaining == 0 or self.lives <= 0:
                    self.end_game("LOSE")
                else:
                    elapsed = frame_time / 1000
                    self.player_invulnerable_remaining = max(
                        0.0, self.player_invulnerable_remaining - elapsed
                    )
                    self.frightened_remaining = max(
                        0.0, self.frightened_remaining - elapsed
                    )
                    arrivals = self.player.update(frame_time, self.tile_size)
                    for position in arrivals:
                        self._collect_player_item(position)
                    self._handle_ghost_collisions()
                    if self.lives > 0:
                        self._update_ghosts(elapsed)
                        self._handle_ghost_collisions()
                    if self.lives > 0 and self.level.is_complete():
                        self._complete_level()

            if self.state == STATE_GAME:
                self.draw_game()
            elif self.state == STATE_PAUSE:
                self.draw_pause()
            elif self.state == STATE_HIGHSCORES:
                self.draw_highscores()
            elif self.state == STATE_INSTRUCTIONS:
                self.draw_instructions()
            elif self.state == STATE_NAME:
                self.draw_name()
            else:
                self.draw_menu()
            self.display.present()
        pygame.quit()
