"""The rules of Flappy Bird. Nothing in here knows about windows, keys or colors.

Positions are in pixels and speeds are in pixels per second. As on screen,
(0, 0) is the top left and y grows downward, so moving up is a negative speed.
"""

import random
from dataclasses import dataclass

WIDTH = 480
HEIGHT = 560  # the sky, down to where the ground starts

BIRD_X = 120  # the bird never moves sideways: the world does
BIRD_WIDTH = 32
BIRD_HEIGHT = 24
GRAVITY = 1400  # how much faster the bird falls, every second
FLAP_SPEED = -420
TOP_FALL_SPEED = 600

SCROLL_SPEED = 160
PIPE_WIDTH = 70
PIPE_GAP = 160  # the opening the bird flies through
PIPE_SPACING = 270  # from the left of one pipe to the left of the next
SHORTEST_PIPE = 60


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
class Pipe:
    """A pair of pipes with a gap between them."""

    x: float
    gap_top: float
    passed: bool = False

    @property
    def right(self):
        return self.x + PIPE_WIDTH

    @property
    def boxes(self):
        gap_bottom = self.gap_top + PIPE_GAP
        return [
            Box(self.x, 0, PIPE_WIDTH, self.gap_top),
            Box(self.x, gap_bottom, PIPE_WIDTH, HEIGHT - gap_bottom),
        ]


class Game:
    def __init__(self):
        self.bird = Box(BIRD_X, (HEIGHT - BIRD_HEIGHT) / 2, BIRD_WIDTH, BIRD_HEIGHT)
        self.bird_vy = 0
        self.distance = 0  # how far the world has scrolled
        self.score = 0
        self.game_over = False
        self.pipes = [make_pipe(WIDTH)]

    def flap(self):
        # Replace the speed instead of adding to it, so every flap feels the same
        # however fast the bird was falling.
        self.bird_vy = FLAP_SPEED

    def step(self, seconds):
        """Move everything on by a moment."""
        if self.game_over:
            return
        self.move_bird(seconds)
        self.scroll(SCROLL_SPEED * seconds)
        self.count_passed_pipes()
        self.check_for_crash()

    def move_bird(self, seconds):
        # Gravity changes the speed, and the speed changes the position.
        self.bird_vy = min(self.bird_vy + GRAVITY * seconds, TOP_FALL_SPEED)
        self.bird.y += self.bird_vy * seconds
        if self.bird.y < 0:
            self.bird.y = 0
            self.bird_vy = 0

    def scroll(self, distance):
        """Move the pipes left, adding new ones on the right and dropping old ones."""
        self.distance += distance
        for pipe in self.pipes:
            pipe.x -= distance
        if self.pipes[-1].x <= WIDTH - PIPE_SPACING:
            self.pipes.append(make_pipe(self.pipes[-1].x + PIPE_SPACING))
        if self.pipes[0].right < 0:
            self.pipes.pop(0)

    def count_passed_pipes(self):
        for pipe in self.pipes:
            if not pipe.passed and pipe.right < self.bird.x:
                pipe.passed = True
                self.score += 1

    def check_for_crash(self):
        hit_ground = self.bird.y + BIRD_HEIGHT >= HEIGHT
        hit_pipe = any(self.bird.overlaps(box) for pipe in self.pipes for box in pipe.boxes)
        self.game_over = hit_ground or hit_pipe


def make_pipe(x):
    return Pipe(x, gap_top=random.uniform(SHORTEST_PIPE, HEIGHT - PIPE_GAP - SHORTEST_PIPE))
