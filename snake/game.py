"""The rules of Snake. Nothing in here knows about windows, keys or colors."""

import random
from collections import deque

GRID_SIZE = 20  # the board is GRID_SIZE x GRID_SIZE cells
MAX_QUEUED_TURNS = 2

# Speeds are in moves per second.
START_SPEED = 8
TOP_SPEED = 15
SPEED_PER_FOOD = 0.25

# A direction is how far to move in (x, y) each step.
# y grows downward, as it does on screen, so UP is negative.
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)


class Game:
    def __init__(self):
        middle = GRID_SIZE // 2
        # The snake is a line of (x, y) cells, head first.
        self.snake = deque(
            [(middle, middle), (middle - 1, middle), (middle - 2, middle)]
        )
        self.direction = RIGHT
        self.queued_turns = deque()
        self.food = self.pick_food_cell()
        self.game_over = False
        self.score = 0

    @property
    def moves_per_second(self):
        return min(START_SPEED + self.score * SPEED_PER_FOOD, TOP_SPEED)

    @property
    def won(self):
        return self.food is None

    def turn(self, new_direction):
        """Remember a turn. Each step uses up one."""
        if len(self.queued_turns) == MAX_QUEUED_TURNS:
            return
        # Compare with where the snake will be heading once earlier turns are done.
        heading = self.queued_turns[-1] if self.queued_turns else self.direction
        if new_direction in (heading, opposite(heading)):
            return
        self.queued_turns.append(new_direction)

    def step(self):
        """Move the snake one cell, then deal with whatever it ran into."""
        if self.game_over:
            return

        if self.queued_turns:
            self.direction = self.queued_turns.popleft()

        head_x, head_y = self.snake[0]
        dx, dy = self.direction
        new_head = (head_x + dx, head_y + dy)

        # Drop the tail before checking for a crash, because the tail moves out of
        # the way in the same step. When eating, keep it: that is all growing is.
        eating = new_head == self.food
        tail = None if eating else self.snake.pop()

        if not in_bounds(new_head) or new_head in self.snake:
            self.snake.append(tail)  # undo, so the snake is drawn where it crashed
            self.game_over = True
            return

        self.snake.appendleft(new_head)
        if eating:
            self.score += 1
            self.food = self.pick_food_cell()
            if self.won:
                self.game_over = True

    def pick_food_cell(self):
        """Return a random empty cell, or None if the snake fills the board."""
        empty = [
            (x, y)
            for x in range(GRID_SIZE)
            for y in range(GRID_SIZE)
            if (x, y) not in self.snake
        ]
        return random.choice(empty) if empty else None


def opposite(direction):
    dx, dy = direction
    return (-dx, -dy)


def in_bounds(cell):
    x, y = cell
    return 0 <= x < GRID_SIZE and 0 <= y < GRID_SIZE
