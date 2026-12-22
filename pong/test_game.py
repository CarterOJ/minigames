import pytest

from game import (
    BALL_SIZE,
    BALL_START_SPEED,
    BALL_TOP_SPEED,
    HEIGHT,
    PADDLE_HEIGHT,
    PADDLE_WIDTH,
    WIDTH,
    WINNING_SCORE,
    Game,
)

STEP = 1 / 120


@pytest.fixture
def game():
    game = Game()
    game.serve_delay = 0
    return game


def put_ball_at_player(game, offset):
    """Place the ball just before the player's paddle, offset from its middle."""
    game.ball.x = game.player.x + PADDLE_WIDTH + 1
    game.ball.y = game.player.center_y - BALL_SIZE / 2 + offset
    game.ball_vx, game.ball_vy = -BALL_START_SPEED, 0


def test_ball_waits_for_the_serve():
    game = Game()
    before = game.ball.x
    game.step(STEP, 0)
    assert game.ball.x == before


def test_paddle_stops_at_the_edges(game):
    for _ in range(240):
        game.serve_delay = 1
        game.step(STEP, -1)
    assert game.player.y == 0
    for _ in range(240):
        game.serve_delay = 1
        game.step(STEP, 1)
    assert game.player.y == HEIGHT - PADDLE_HEIGHT


def test_ball_bounces_off_the_top_wall(game):
    game.ball.y = 1
    game.ball_vx, game.ball_vy = 0, -400
    game.step(STEP, 0)
    assert game.ball.y == 0
    assert game.ball_vy == 400


@pytest.mark.parametrize("offset, expected", [(-30, -1), (0, 0), (30, 1)])
def test_where_the_ball_hits_decides_where_it_goes(game, offset, expected):
    put_ball_at_player(game, offset)
    game.step(STEP, 0)
    assert game.ball_vx > 0
    assert (game.ball_vy > 0) - (game.ball_vy < 0) == expected


def test_each_hit_speeds_the_ball_up_to_a_limit(game):
    put_ball_at_player(game, 0)
    game.step(STEP, 0)
    assert game.ball_speed > BALL_START_SPEED
    for _ in range(100):
        game.hit_ball(game.player, 1)
    assert game.ball_speed == BALL_TOP_SPEED


def test_ball_at_top_speed_cannot_skip_past_a_paddle():
    assert BALL_TOP_SPEED * STEP < PADDLE_WIDTH


def test_missing_the_ball_gives_the_other_side_a_point(game):
    game.ball.x = WIDTH + 1
    game.ball_vx = 400
    game.step(STEP, 0)
    assert (game.player_score, game.computer_score) == (1, 0)
    assert game.ball_vx > 0  # the computer lost the point, so it receives
    assert game.serve_delay > 0


def test_first_to_the_winning_score_wins(game):
    game.player_score = WINNING_SCORE - 1
    game.ball.x = WIDTH + 1
    game.ball_vx = 400
    game.step(STEP, 0)
    assert game.game_over
    assert game.player_won
