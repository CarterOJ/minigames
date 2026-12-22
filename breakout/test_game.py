import pytest

from game import (
    BALL_SIZE,
    BALL_TOP_SPEED,
    BRICK_HEIGHT,
    BRICK_WIDTH,
    HEIGHT,
    PADDLE_HEIGHT,
    PADDLE_WIDTH,
    POINTS_PER_BRICK,
    START_LIVES,
    WIDTH,
    Brick,
    Game,
)
from levels import COLUMNS, LEVELS

STEP = 1 / 120


def make_brick(x=300, y=200, hits_left=1):
    return Brick(x, y, BRICK_WIDTH, BRICK_HEIGHT, row=0, hits_left=hits_left)


@pytest.fixture
def game():
    """A game with the ball in flight and two bricks: one to hit, one far away."""
    game = Game()
    game.launch_ball()
    game.bricks = [make_brick(), make_brick(x=0, y=0)]
    return game


def move_ball(game, x, y, vx, vy):
    game.ball.x, game.ball.y = x, y
    game.ball_vx, game.ball_vy = vx, vy


def test_ball_rides_on_the_paddle_until_launched():
    game = Game()
    game.step(STEP, 1)
    assert game.ball.center_x == game.paddle.center_x
    game.launch_ball()
    game.step(STEP, 0)
    assert game.ball_vy < 0


def test_paddle_stops_at_the_edges():
    game = Game()
    for _ in range(240):
        game.step(STEP, 1)
    assert game.paddle.x == WIDTH - PADDLE_WIDTH


def test_hitting_a_brick_from_below_reverses_only_up_and_down(game):
    move_ball(game, 330, 200 + BRICK_HEIGHT + 1, 100, -400)
    game.step(STEP, 0)
    assert (game.ball_vx, game.ball_vy) == (100, 400)
    assert len(game.bricks) == 1
    assert game.score == POINTS_PER_BRICK


def test_hitting_a_brick_from_the_side_reverses_only_left_and_right(game):
    move_ball(game, 300 - BALL_SIZE - 1, 206, 400, 50)
    game.step(STEP, 0)
    assert (game.ball_vx, game.ball_vy) == (-400, 50)
    assert len(game.bricks) == 1


def test_hitting_two_bricks_at_once_breaks_the_nearest(game):
    left, right = make_brick(x=300), make_brick(x=300 + BRICK_WIDTH)
    game.bricks = [left, right]
    # Across the join, but mostly on the right.
    move_ball(game, right.x - 2, 200 + BRICK_HEIGHT + 1, 0, -400)
    game.step(STEP, 0)
    assert game.bricks == [left]


def test_tough_brick_takes_two_hits(game):
    brick = make_brick(hits_left=2)
    game.bricks = [brick, make_brick(x=0, y=0)]
    game.damage(brick)
    assert brick in game.bricks
    assert game.score == 0
    game.damage(brick)
    assert brick not in game.bricks


@pytest.mark.parametrize("offset, expected", [(-30, -1), (0, 0), (30, 1)])
def test_where_the_ball_hits_the_paddle_decides_where_it_goes(game, offset, expected):
    x = game.paddle.center_x - BALL_SIZE / 2 + offset
    move_ball(game, x, game.paddle.y - BALL_SIZE - 1, 0, 400)
    game.step(STEP, 0)
    assert game.ball_vy < 0
    assert (game.ball_vx > 0) - (game.ball_vx < 0) == expected


def test_missing_the_ball_costs_a_life(game):
    move_ball(game, 10, HEIGHT, 0, 400)
    game.step(STEP, 0)
    assert game.lives == START_LIVES - 1
    assert not game.ball_launched
    assert not game.game_over


def test_losing_the_last_life_ends_the_game(game):
    game.lives = 1
    move_ball(game, 10, HEIGHT, 0, 400)
    game.step(STEP, 0)
    assert game.game_over
    assert not game.won


def test_clearing_the_bricks_starts_the_next_level(game):
    game.bricks = []
    game.step(STEP, 0)
    assert game.level_index == 1
    assert game.bricks
    assert not game.ball_launched


def test_clearing_the_last_level_wins(game):
    game.level_index = len(LEVELS) - 1
    game.bricks = []
    game.step(STEP, 0)
    assert game.won
    assert game.game_over


def test_ball_at_top_speed_cannot_skip_past_anything():
    assert BALL_TOP_SPEED * STEP < min(BRICK_HEIGHT, PADDLE_HEIGHT)


def test_every_level_row_is_the_right_width():
    assert all(len(row) == COLUMNS for level in LEVELS for row in level)
