"""The rules of Emberfoot. Nothing in here knows about windows, keys or colors.

Positions are in pixels and speeds are in pixels per second. As on screen,
(0, 0) is the top left and y grows downward, so moving up is a negative speed.
"""

from dataclasses import dataclass

from levels import LEVELS

TILE = 40

PLAYER_WIDTH = 28
PLAYER_HEIGHT = 32
RUN_SPEED = 260
GROUND_GRIP = 2400  # how quickly you speed up and stop on the ground
AIR_GRIP = 1500  # the same in the air, where you have less control

GRAVITY = 2000
JUMP_SPEED = -720
SHORT_JUMP_SPEED = -250  # letting go of jump early slows the rise to this
TOP_FALL_SPEED = 900
LATE_JUMP_TIME = 0.08  # seconds after leaving a ledge that you can still jump
EARLY_JUMP_TIME = 0.1  # seconds before landing that a jump press still counts

WISP_SPEED = 70


@dataclass
class Box:
    """A rectangle, placed by its top left corner."""

    x: float
    y: float
    width: float
    height: float

    def overlaps(self, other):
        return (
            self.x < other.x + other.width
            and other.x < self.x + self.width
            and self.y < other.y + other.height
            and other.y < self.y + self.height
        )


@dataclass
class Wisp(Box):
    direction: int = 1


class Game:
    def __init__(self):
        self.time = 0
        self.falls = 0
        self.sparks_found = 0
        self.won = False
        self.start_level(0)

    def start_level(self, index):
        self.level_index = index
        layout = LEVELS[index]
        self.width = max(len(row) for row in layout) * TILE
        self.height = len(layout) * TILE
        self.solid = set()  # (column, row) of every solid tile
        self.water = []
        self.sparks = []
        self.wisps = []
        for row, line in enumerate(layout):
            for column, character in enumerate(line):
                x, y = column * TILE, row * TILE
                if character == "#":
                    self.solid.add((column, row))
                elif character == "~":
                    self.water.append(Box(x, y + 12, TILE, TILE - 12))
                elif character == "*":
                    self.sparks.append(Box(x + 13, y + 13, 14, 14))
                elif character == "w":
                    self.wisps.append(Wisp(x + 6, y + 10, 28, 28))
                elif character == "H":
                    self.hearth = Box(x, y, TILE, TILE)
                elif character == "S":
                    self.start = (x + (TILE - PLAYER_WIDTH) / 2, y + TILE - PLAYER_HEIGHT)
        self.place_player()

    def place_player(self):
        self.player = Box(*self.start, PLAYER_WIDTH, PLAYER_HEIGHT)
        self.vx = self.vy = 0
        self.facing = 1
        self.late_jump = 0  # time left in which you count as standing on something
        self.early_jump = 0  # time left in which a jump press is remembered

    def press_jump(self):
        self.early_jump = EARLY_JUMP_TIME

    def step(self, seconds, direction, holding_jump):
        """Move everything on by a moment. direction is -1 (left), 0 or 1 (right)."""
        if self.won:
            return
        self.time += seconds
        self.run(seconds, direction)
        self.jump_and_fall(seconds, holding_jump)
        self.move_player_across(self.vx * seconds)
        self.move_player_down(self.vy * seconds)
        for wisp in self.wisps:
            self.move_wisp(wisp, seconds)
        self.touch_things()

    def run(self, seconds, direction):
        """Ease toward the speed the player wants, instead of jumping straight to it."""
        if direction:
            self.facing = direction
        change = (GROUND_GRIP if self.late_jump > 0 else AIR_GRIP) * seconds
        self.vx += clamp(direction * RUN_SPEED - self.vx, -change, change)

    def jump_and_fall(self, seconds, holding_jump):
        self.vy = min(self.vy + GRAVITY * seconds, TOP_FALL_SPEED)
        if self.early_jump > 0 and self.late_jump > 0:
            self.vy = JUMP_SPEED
            self.early_jump = self.late_jump = 0
        elif not holding_jump:
            self.vy = max(self.vy, SHORT_JUMP_SPEED)
        self.early_jump = max(0, self.early_jump - seconds)
        self.late_jump = max(0, self.late_jump - seconds)

    def move_player_across(self, distance):
        self.player.x = clamp(self.player.x + distance, 0, self.width - PLAYER_WIDTH)
        for tile in self.solid_tiles_touching(self.player):
            self.player.x = tile.x - PLAYER_WIDTH if distance > 0 else tile.x + TILE
            self.vx = 0

    def move_player_down(self, distance):
        self.player.y += distance
        for tile in self.solid_tiles_touching(self.player):
            if distance > 0:
                self.player.y = tile.y - PLAYER_HEIGHT
                self.late_jump = LATE_JUMP_TIME  # standing on something
            else:
                self.player.y = tile.y + TILE
            self.vy = 0

    def solid_tiles_touching(self, box):
        """Look only at the few grid cells the box covers, not at every tile."""
        columns = range(int(box.x // TILE), int((box.x + box.width) // TILE) + 1)
        rows = range(int(box.y // TILE), int((box.y + box.height) // TILE) + 1)
        tiles = [
            Box(column * TILE, row * TILE, TILE, TILE)
            for column in columns
            for row in rows
            if (column, row) in self.solid
        ]
        return [tile for tile in tiles if box.overlaps(tile)]

    def move_wisp(self, wisp, seconds):
        """Drift along, turning back at walls and ledges."""
        wisp.x += wisp.direction * WISP_SPEED * seconds
        front = wisp.x + wisp.width if wisp.direction > 0 else wisp.x
        column, row = int(front // TILE), int(wisp.y // TILE)
        blocked = (column, row) in self.solid or not 0 <= front < self.width
        if blocked or (column, row + 1) not in self.solid:
            wisp.direction = -wisp.direction

    def touch_things(self):
        left = [spark for spark in self.sparks if not self.player.overlaps(spark)]
        self.sparks_found += len(self.sparks) - len(left)
        self.sparks = left

        fell_out = self.player.y > self.height
        if fell_out or any(self.player.overlaps(box) for box in self.water + self.wisps):
            self.falls += 1
            self.place_player()
        elif self.player.overlaps(self.hearth):
            if self.level_index + 1 < len(LEVELS):
                self.start_level(self.level_index + 1)
            else:
                self.won = True


def clamp(value, lowest, highest):
    return max(lowest, min(value, highest))
