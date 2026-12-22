"""The rules of Moth Swarm. Nothing in here knows about windows, keys or colors.

Positions are in pixels and speeds are in pixels per second. As on screen,
(0, 0) is the top left and y grows downward.
"""

import math
import random
from dataclasses import dataclass

from art import SWARMS

WIDTH = 800
HEIGHT = 600
START_LIVES = 3
POINTS_PER_MOTH = 10

PLAYER_WIDTH = 36
PLAYER_HEIGHT = 20
PLAYER_Y = HEIGHT - 45
PLAYER_SPEED = 350
SAFE_TIME = 1.5  # seconds you can't be hurt after being hit

SPARK_WIDTH = 4
SPARK_HEIGHT = 12
SPARK_SPEED = 600
SPARK_COOLDOWN = 0.35  # seconds between shots

DUST_SIZE = 8
DUST_SPEED = 220
DUST_WAIT = (0.5, 1.3)  # shortest and longest seconds between drops

LANTERN_COUNT = 4
LANTERN_SIZE = 40
LANTERN_Y = HEIGHT - 130
FULL_BRIGHTNESS = 3  # how many dust hits put a lantern out

MOTH_WIDTH = 36
MOTH_HEIGHT = 24
MOTH_SPACING_X = 56
MOTH_SPACING_Y = 40
SWARM_TOP = 30
SWAY_DISTANCE = 110  # how far the swarm swings each way
SWAY_RATE = 0.8
SINK_SPEED = 7
FASTER_PER_WAVE = 0.15


@dataclass
class Box:
    """A rectangle, placed by its top left corner."""

    x: float
    y: float
    width: float
    height: float

    @property
    def center_x(self):
        return self.x + self.width / 2

    def overlaps(self, other):
        return (
            self.x < other.x + other.width
            and other.x < self.x + self.width
            and self.y < other.y + other.height
            and other.y < self.y + self.height
        )


@dataclass
class Moth(Box):
    row: int
    home_x: float  # its place in the swarm, before any swaying or sinking
    home_y: float


@dataclass
class Lantern(Box):
    brightness: int = FULL_BRIGHTNESS


class Game:
    def __init__(self):
        self.score = 0
        self.lives = START_LIVES
        self.player = Box((WIDTH - PLAYER_WIDTH) / 2, PLAYER_Y, PLAYER_WIDTH, PLAYER_HEIGHT)
        self.safe_time = 0
        self.cooldown = 0
        self.start_wave(0)

    def start_wave(self, wave):
        self.wave = wave
        self.pace = 1 + wave * FASTER_PER_WAVE
        self.swarm_time = 0
        self.moths = build_swarm(SWARMS[wave % len(SWARMS)])
        self.lanterns = build_lanterns()
        self.sparks = []
        self.dust = []
        self.dust_wait = max(DUST_WAIT)

    @property
    def moths_arrived(self):
        return any(moth.y + MOTH_HEIGHT >= LANTERN_Y for moth in self.moths)

    @property
    def game_over(self):
        return self.lives == 0 or not self.lanterns or self.moths_arrived

    def step(self, seconds, direction, shooting):
        """Move everything on by a moment. direction is -1 (left), 0 or 1 (right)."""
        if self.game_over:
            return
        self.move_player(seconds, direction)
        self.shoot(seconds, shooting)
        self.move_swarm(seconds)
        self.drop_dust(seconds)
        self.move_shots(seconds)
        self.hit_moths()
        self.hit_lanterns()
        self.hit_player(seconds)
        if not self.moths:
            self.start_wave(self.wave + 1)

    def move_player(self, seconds, direction):
        x = self.player.x + direction * PLAYER_SPEED * seconds
        self.player.x = max(0, min(x, WIDTH - PLAYER_WIDTH))

    def shoot(self, seconds, shooting):
        self.cooldown = max(0, self.cooldown - seconds)
        if shooting and self.cooldown == 0:
            x = self.player.center_x - SPARK_WIDTH / 2
            self.sparks.append(Box(x, PLAYER_Y - SPARK_HEIGHT, SPARK_WIDTH, SPARK_HEIGHT))
            self.cooldown = SPARK_COOLDOWN

    def move_swarm(self, seconds):
        """Work out one offset for the whole swarm, so it moves as a group."""
        self.swarm_time += seconds * self.pace
        across = SWAY_DISTANCE * math.sin(self.swarm_time * SWAY_RATE)
        down = SINK_SPEED * self.swarm_time
        for moth in self.moths:
            moth.x = moth.home_x + across
            moth.y = moth.home_y + down

    def drop_dust(self, seconds):
        self.dust_wait -= seconds * self.pace
        if self.dust_wait <= 0:
            moth = random.choice(self.moths)
            x = moth.center_x - DUST_SIZE / 2
            self.dust.append(Box(x, moth.y + MOTH_HEIGHT, DUST_SIZE, DUST_SIZE))
            self.dust_wait = random.uniform(*DUST_WAIT)

    def move_shots(self, seconds):
        for spark in self.sparks:
            spark.y -= SPARK_SPEED * seconds
        for dust in self.dust:
            dust.y += DUST_SPEED * seconds
        self.sparks = [spark for spark in self.sparks if spark.y + SPARK_HEIGHT > 0]
        self.dust = [dust for dust in self.dust if dust.y < HEIGHT]

    def hit_moths(self):
        # Loop over a copy, because removing from a list while looping over it skips items.
        for spark in self.sparks[:]:
            moth = first_touching(spark, self.moths)
            if moth:
                self.sparks.remove(spark)
                self.moths.remove(moth)
                self.score += POINTS_PER_MOTH

    def hit_lanterns(self):
        for dust in self.dust[:]:
            lantern = first_touching(dust, self.lanterns)
            if lantern:
                self.dust.remove(dust)
                lantern.brightness -= 1
                if lantern.brightness == 0:
                    self.lanterns.remove(lantern)

    def hit_player(self, seconds):
        self.safe_time = max(0, self.safe_time - seconds)
        if self.safe_time == 0 and first_touching(self.player, self.dust):
            self.lives -= 1
            self.safe_time = SAFE_TIME


def first_touching(box, others):
    return next((other for other in others if box.overlaps(other)), None)


def build_swarm(shape):
    """Turn a swarm's text into moths, centered on the screen."""
    columns = len(shape[0])
    left = (WIDTH - (columns - 1) * MOTH_SPACING_X - MOTH_WIDTH) / 2
    moths = []
    for row, line in enumerate(shape):
        for column, character in enumerate(line):
            if character == "m":
                x = left + column * MOTH_SPACING_X
                y = SWARM_TOP + row * MOTH_SPACING_Y
                moths.append(Moth(x, y, MOTH_WIDTH, MOTH_HEIGHT, row, home_x=x, home_y=y))
    return moths


def build_lanterns():
    section = WIDTH / LANTERN_COUNT
    return [
        Lantern((i + 0.5) * section - LANTERN_SIZE / 2, LANTERN_Y, LANTERN_SIZE, LANTERN_SIZE)
        for i in range(LANTERN_COUNT)
    ]
