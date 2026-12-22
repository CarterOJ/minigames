"""The rules of Pong. Nothing in here knows about windows, keys or colors.

Positions are in pixels and speeds are in pixels per second. As on screen,
(0, 0) is the top left and y grows downward.
"""

import math
import random
from dataclasses import dataclass

WIDTH = 800
HEIGHT = 600
WINNING_SCORE = 7

PADDLE_WIDTH = 12
PADDLE_HEIGHT = 90
PADDLE_MARGIN = 30  # gap between a paddle and the edge behind it
PLAYER_SPEED = 500
COMPUTER_SPEED = 260  # raise this to make the computer harder to beat

BALL_SIZE = 12
BALL_START_SPEED = 400
BALL_TOP_SPEED = 900
SPEED_UP_PER_HIT = 1.05
MAX_BOUNCE_ANGLE = math.radians(50)
MAX_SERVE_ANGLE = math.radians(25)
SERVE_DELAY = 1.0  # seconds


@dataclass
class Box:
    """A rectangle, placed by its top left corner."""

    x: float
    y: float
    width: float
    height: float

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


class Game:
    def __init__(self):
        middle = (HEIGHT - PADDLE_HEIGHT) / 2
        self.player = Box(PADDLE_MARGIN, middle, PADDLE_WIDTH, PADDLE_HEIGHT)
        self.computer = Box(
            WIDTH - PADDLE_MARGIN - PADDLE_WIDTH, middle, PADDLE_WIDTH, PADDLE_HEIGHT
        )
        self.player_score = 0
        self.computer_score = 0
        self.serve(random.choice((-1, 1)))

    @property
    def game_over(self):
        return max(self.player_score, self.computer_score) >= WINNING_SCORE

    @property
    def player_won(self):
        return self.player_score >= WINNING_SCORE

    def serve(self, side):
        """Put the ball in the middle, ready to go left (-1) or right (1)."""
        self.ball = Box((WIDTH - BALL_SIZE) / 2, (HEIGHT - BALL_SIZE) / 2, BALL_SIZE, BALL_SIZE)
        self.ball_speed = BALL_START_SPEED
        self.aim_ball(side, random.uniform(-MAX_SERVE_ANGLE, MAX_SERVE_ANGLE))
        self.serve_delay = SERVE_DELAY

    def aim_ball(self, side, angle):
        """Split the ball's speed into how fast it moves across and down."""
        self.ball_vx = side * self.ball_speed * math.cos(angle)
        self.ball_vy = self.ball_speed * math.sin(angle)

    def step(self, seconds, player_direction):
        """Move everything on by a moment. player_direction is -1 (up), 0 or 1 (down)."""
        if self.game_over:
            return

        move_paddle(self.player, player_direction * PLAYER_SPEED * seconds)
        self.move_computer(seconds)

        if self.serve_delay > 0:
            self.serve_delay -= seconds
            return

        self.ball.x += self.ball_vx * seconds
        self.ball.y += self.ball_vy * seconds
        self.bounce_off_walls()
        self.bounce_off_paddles()
        self.check_for_point()

    def move_computer(self, seconds):
        """Follow the ball when it is coming, otherwise drift back to the middle."""
        target = self.ball.center_y if self.ball_vx > 0 else HEIGHT / 2
        distance = target - self.computer.center_y
        # Never go past the target, or the paddle would shake back and forth.
        furthest = COMPUTER_SPEED * seconds
        move_paddle(self.computer, clamp(distance, -furthest, furthest))

    def bounce_off_walls(self):
        # Set the direction instead of flipping it, so the ball can't get stuck
        # flipping back and forth inside the wall.
        if self.ball.y < 0:
            self.ball.y = 0
            self.ball_vy = abs(self.ball_vy)
        elif self.ball.y > HEIGHT - BALL_SIZE:
            self.ball.y = HEIGHT - BALL_SIZE
            self.ball_vy = -abs(self.ball_vy)

    def bounce_off_paddles(self):
        # Only check the paddle the ball is heading for, so one hit counts once.
        if self.ball_vx < 0 and self.ball.overlaps(self.player):
            self.ball.x = self.player.x + PADDLE_WIDTH
            self.hit_ball(self.player, 1)
        elif self.ball_vx > 0 and self.ball.overlaps(self.computer):
            self.ball.x = self.computer.x - BALL_SIZE
            self.hit_ball(self.computer, -1)

    def hit_ball(self, paddle, side):
        """Send the ball back, steeper the further from the paddle's middle it hit."""
        furthest = (PADDLE_HEIGHT + BALL_SIZE) / 2
        offset = (self.ball.center_y - paddle.center_y) / furthest  # -1 (top) to 1 (bottom)
        self.ball_speed = min(self.ball_speed * SPEED_UP_PER_HIT, BALL_TOP_SPEED)
        self.aim_ball(side, offset * MAX_BOUNCE_ANGLE)

    def check_for_point(self):
        # Whoever lost the point gets the next serve coming toward them.
        if self.ball.x + BALL_SIZE < 0:
            self.computer_score += 1
            self.serve(-1)
        elif self.ball.x > WIDTH:
            self.player_score += 1
            self.serve(1)


def move_paddle(paddle, distance):
    paddle.y = clamp(paddle.y + distance, 0, HEIGHT - PADDLE_HEIGHT)


def clamp(value, lowest, highest):
    return max(lowest, min(value, highest))
