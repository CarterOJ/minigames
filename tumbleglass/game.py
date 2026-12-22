"""The rules of Tumbleglass. Nothing in here knows about windows, keys or colors.

The board is a grid of (x, y) cells. As on screen, (0, 0) is the top left and
y grows downward, so cells with a negative y are above the top of the board.
"""

import random
from dataclasses import dataclass

COLUMNS = 9
ROWS = 14
COLOR_COUNT = 4
GROUP_SIZE = 5  # how many touching tiles of one color it takes to shatter

START_FALL_WAIT = 0.8  # seconds between drops
FASTEST_FALL_WAIT = 0.15
FAST_FALL_WAIT = 0.05  # while the player holds down
FASTER_PER_LEVEL = 0.88
TILES_PER_LEVEL = 40
SHATTER_TIME = 0.35  # seconds a group glows before it disappears
POINTS_PER_TILE = 10

# Each shape is a list of cells, measured from the point it turns around.
SHAPES = [
    [(0, 0), (1, 0)],  # pair
    [(-1, 0), (0, 0), (1, 0)],  # bar
    [(0, 0), (1, 0), (0, 1)],  # corner
    [(-1, -1), (-1, 0), (0, 0), (1, 0), (1, -1)],  # cup
    [(0, -1), (-1, 0), (0, 0), (1, 0), (0, 1)],  # plus
    [(-1, -1), (-1, 0), (0, 0), (0, 1), (1, 1)],  # stairs
]


@dataclass
class Piece:
    x: int
    y: int
    tiles: list  # ((dx, dy), color) for each tile

    def cells(self):
        return [(self.x + dx, self.y + dy) for (dx, dy), _ in self.tiles]

    def moved(self, dx, dy):
        return Piece(self.x + dx, self.y + dy, self.tiles)

    def rotated(self):
        """A quarter turn clockwise: what was above is now to the right."""
        return Piece(self.x, self.y, [((-dy, dx), color) for (dx, dy), color in self.tiles])


class Game:
    def __init__(self):
        self.board = {}  # (x, y) -> color, for landed tiles only
        self.score = 0
        self.tiles_shattered = 0
        self.chain = 0
        self.shattering = set()
        self.shatter_time = 0
        self.fall_time = 0
        self.game_over = False
        self.bag = []
        self.next_piece = self.draw_piece()
        self.start_next_piece()

    @property
    def level(self):
        return self.tiles_shattered // TILES_PER_LEVEL + 1

    @property
    def fall_wait(self):
        return max(START_FALL_WAIT * FASTER_PER_LEVEL ** (self.level - 1), FASTEST_FALL_WAIT)

    def draw_piece(self):
        """Take a shape from a shuffled bag, refilling it when it is empty."""
        if not self.bag:
            self.bag = random.sample(SHAPES, len(SHAPES))
        shape = self.bag.pop()
        colors = random.sample(range(COLOR_COUNT), 2)
        top = min(dy for _, dy in shape)
        return Piece(COLUMNS // 2, -top, [(cell, random.choice(colors)) for cell in shape])

    def start_next_piece(self):
        self.piece = self.next_piece
        self.next_piece = self.draw_piece()
        self.fall_time = 0
        self.chain = 0
        overflowing = any(y < 0 for _, y in self.board)
        if overflowing or not self.fits(self.piece):
            self.game_over = True

    def fits(self, piece):
        return all(
            0 <= x < COLUMNS and y < ROWS and (x, y) not in self.board for x, y in piece.cells()
        )

    @property
    def can_steer(self):
        return self.piece is not None and not self.game_over

    def move(self, direction):
        """Move one cell left (-1) or right (1), if there is room."""
        if self.can_steer and self.fits(self.piece.moved(direction, 0)):
            self.piece = self.piece.moved(direction, 0)

    def rotate(self):
        """Turn the piece, nudging it sideways if a wall or tile is in the way."""
        if not self.can_steer:
            return
        turned = self.piece.rotated()
        for nudge in (0, -1, 1):
            if self.fits(turned.moved(nudge, 0)):
                self.piece = turned.moved(nudge, 0)
                return

    def landing_piece(self):
        """Where the piece would stop if it fell straight down."""
        piece = self.piece
        while self.fits(piece.moved(0, 1)):
            piece = piece.moved(0, 1)
        return piece

    def drop(self):
        if self.can_steer:
            self.piece = self.landing_piece()
            self.land()

    def step(self, seconds, fast=False):
        """Move time on by a moment. fast is whether the player is holding down."""
        if self.game_over:
            return
        if self.shattering:
            self.shatter_time -= seconds
            if self.shatter_time <= 0:
                self.finish_shattering()
            return

        # A resting piece always gets the full wait, so there is time to slide it.
        resting = not self.fits(self.piece.moved(0, 1))
        self.fall_time += seconds
        if self.fall_time >= (FAST_FALL_WAIT if fast and not resting else self.fall_wait):
            self.fall_time = 0
            if resting:
                self.land()
            else:
                self.piece = self.piece.moved(0, 1)

    def land(self):
        """Break the piece into loose tiles on the board."""
        for (dx, dy), color in self.piece.tiles:
            self.board[self.piece.x + dx, self.piece.y + dy] = color
        self.piece = None
        self.settle()
        self.look_for_groups()

    def settle(self):
        """Let every tile fall until it rests on the floor or another tile."""
        settled = {}
        for x in range(COLUMNS):
            column = sorted((y for cx, y in self.board if cx == x), reverse=True)
            for height, y in enumerate(column):
                settled[x, ROWS - 1 - height] = self.board[x, y]
        self.board = settled

    def look_for_groups(self):
        """Start shattering any groups. If there are none, bring in the next piece."""
        self.shattering = find_groups(self.board)
        if self.shattering:
            self.chain += 1
            self.shatter_time = SHATTER_TIME
        else:
            self.start_next_piece()

    def finish_shattering(self):
        for cell in self.shattering:
            del self.board[cell]
        self.tiles_shattered += len(self.shattering)
        self.score += len(self.shattering) * POINTS_PER_TILE * self.chain
        self.settle()
        self.look_for_groups()  # what just fell may have made a new group: a chain


def find_groups(board):
    """Return every cell that belongs to a big enough group of one color."""
    found = set()
    visited = set()
    for start in board:
        if start not in visited:
            group = connected_cells(board, start)
            visited |= group
            if len(group) >= GROUP_SIZE:
                found |= group
    return found


def connected_cells(board, start):
    """Spread out from one cell to every touching cell of the same color."""
    group = {start}
    to_check = [start]
    while to_check:
        x, y = to_check.pop()
        for neighbor in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if neighbor not in group and board.get(neighbor) == board[start]:
                group.add(neighbor)
                to_check.append(neighbor)
    return group
