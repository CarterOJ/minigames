"""The rules of Breakout. Nothing in here knows about windows, keys or colors.

Positions are in pixels and speeds are in pixels per second. As on screen,
(0, 0) is the top left and y grows downward.
"""

import math
import random
from dataclasses import dataclass

from levels import COLUMNS, LEVELS

WIDTH = 800
HEIGHT = 600
START_LIVES = 3
POINTS_PER_BRICK = 10

BRICK_WIDTH = WIDTH / COLUMNS
BRICK_HEIGHT = 24
BRICKS_TOP = 50  # gap above the first row, so the ball can get behind the bricks

PADDLE_WIDTH = 120
PADDLE_HEIGHT = 12
PADDLE_Y = HEIGHT - 40
PADDLE_SPEED = 600

BALL_SIZE = 12
BALL_START_SPEED = 360
EXTRA_SPEED_PER_LEVEL = 40
BALL_TOP_SPEED = 650
SPEED_UP_PER_HIT = 1.02
MAX_BOUNCE_ANGLE = math.radians(60)
MAX_LAUNCH_ANGLE = math.radians(20)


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

    @property
    def center_y(self):
        return self.y + self.height / 2

    def overlaps(self, other):
        return (
            self.x < other.x + other.width
            and other.x < self.x + self.width
            and self.y < other.y + other.height
            and other.y < self.y + self.height
        )


@dataclass
class Brick(Box):
    row: int
    hits_left: int


class Game:
    def __init__(self):
        self.score = 0
        self.lives = START_LIVES
        self.won = False
        self.paddle = Box((WIDTH - PADDLE_WIDTH) / 2, PADDLE_Y, PADDLE_WIDTH, PADDLE_HEIGHT)
        self.ball = Box(0, 0, BALL_SIZE, BALL_SIZE)
        self.start_level(0)

    @property
    def game_over(self):
        return self.won or self.lives == 0

    def start_level(self, index):
        self.level_index = index
        self.bricks = build_bricks(LEVELS[index])
        self.reset_ball()

    def reset_ball(self):
        """Put the ball back on the paddle, waiting to be launched."""
        self.ball_launched = False
        self.ball_speed = BALL_START_SPEED + self.level_index * EXTRA_SPEED_PER_LEVEL
        self.ball_vx = self.ball_vy = 0
        self.carry_ball()

    def carry_ball(self):
        self.ball.x = self.paddle.center_x - BALL_SIZE / 2
        self.ball.y = self.paddle.y - BALL_SIZE

    def launch_ball(self):
        if not self.ball_launched and not self.game_over:
            self.ball_launched = True
            self.aim_ball(random.uniform(-MAX_LAUNCH_ANGLE, MAX_LAUNCH_ANGLE))

    def aim_ball(self, angle):
        """Send the ball upward. 0 is straight up, and positive leans right."""
        self.ball_vx = self.ball_speed * math.sin(angle)
        self.ball_vy = -self.ball_speed * math.cos(angle)

    def step(self, seconds, paddle_direction):
        """Move everything on by a moment. paddle_direction is -1 (left), 0 or 1 (right)."""
        if self.game_over:
            return

        self.paddle.x += paddle_direction * PADDLE_SPEED * seconds
        self.paddle.x = clamp(self.paddle.x, 0, WIDTH - PADDLE_WIDTH)

        if not self.ball_launched:
            self.carry_ball()
            return

        # Move across and then down, checking for bricks after each. Whichever
        # move caused the hit tells us which way to bounce.
        self.move_ball_across(self.ball_vx * seconds)
        self.move_ball_down(self.ball_vy * seconds)
        self.bounce_off_paddle()

        if not self.bricks:
            self.finish_level()
        elif self.ball.y > HEIGHT:
            self.lives -= 1
            self.reset_ball()

    def move_ball_across(self, distance):
        self.ball.x += distance
        if self.ball.x < 0:
            self.ball.x = 0
            self.ball_vx = abs(self.ball_vx)
        elif self.ball.x > WIDTH - BALL_SIZE:
            self.ball.x = WIDTH - BALL_SIZE
            self.ball_vx = -abs(self.ball_vx)

        brick = self.find_hit_brick()
        if brick:
            self.ball.x = brick.x - BALL_SIZE if distance > 0 else brick.x + brick.width
            self.ball_vx = -self.ball_vx
            self.damage(brick)

    def move_ball_down(self, distance):
        self.ball.y += distance
        if self.ball.y < 0:
            self.ball.y = 0
            self.ball_vy = abs(self.ball_vy)

        brick = self.find_hit_brick()
        if brick:
            self.ball.y = brick.y - BALL_SIZE if distance > 0 else brick.y + brick.height
            self.ball_vy = -self.ball_vy
            self.damage(brick)

    def find_hit_brick(self):
        """Return the brick the ball is touching, or the nearest if it touches two."""
        touching = [brick for brick in self.bricks if self.ball.overlaps(brick)]
        return min(touching, key=self.distance_to_ball, default=None)

    def distance_to_ball(self, box):
        return math.hypot(box.center_x - self.ball.center_x, box.center_y - self.ball.center_y)

    def damage(self, brick):
        brick.hits_left -= 1
        if brick.hits_left == 0:
            self.bricks.remove(brick)
            self.score += POINTS_PER_BRICK

    def bounce_off_paddle(self):
        """Send the ball back up, leaning further the further from the middle it hit."""
        if self.ball_vy > 0 and self.ball.overlaps(self.paddle):
            self.ball.y = self.paddle.y - BALL_SIZE
            furthest = (PADDLE_WIDTH + BALL_SIZE) / 2
            offset = (self.ball.center_x - self.paddle.center_x) / furthest  # -1 to 1
            self.ball_speed = min(self.ball_speed * SPEED_UP_PER_HIT, BALL_TOP_SPEED)
            self.aim_ball(offset * MAX_BOUNCE_ANGLE)

    def finish_level(self):
        if self.level_index + 1 < len(LEVELS):
            self.start_level(self.level_index + 1)
        else:
            self.won = True


def build_bricks(layout):
    """Turn a level's text into bricks."""
    return [
        Brick(
            x=column * BRICK_WIDTH,
            y=BRICKS_TOP + row * BRICK_HEIGHT,
            width=BRICK_WIDTH,
            height=BRICK_HEIGHT,
            row=row,
            hits_left=int(character),
        )
        for row, line in enumerate(layout)
        for column, character in enumerate(line)
        if character != "."
    ]


def clamp(value, lowest, highest):
    return max(lowest, min(value, highest))
