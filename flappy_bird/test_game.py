import pytest

from game import (
    BIRD_HEIGHT,
    BIRD_X,
    FLAP_SPEED,
    HEIGHT,
    PIPE_GAP,
    PIPE_SPACING,
    PIPE_WIDTH,
    SHORTEST_PIPE,
    TOP_FALL_SPEED,
    WIDTH,
    Game,
    Pipe,
    make_pipe,
)

STEP = 1 / 120


@pytest.fixture
def game():
    return Game()


def test_gravity_makes_the_bird_fall_faster_and_faster(game):
    start = game.bird.y
    game.step(STEP)
    first_drop = game.bird.y - start
    game.step(STEP)
    second_drop = game.bird.y - start - first_drop
    assert 0 < first_drop < second_drop


def test_falling_speed_has_a_limit(game):
    game.bird_vy = TOP_FALL_SPEED
    game.step(STEP)
    assert game.bird_vy == TOP_FALL_SPEED


def test_every_flap_is_the_same_strength(game):
    game.bird_vy = 500
    game.flap()
    assert game.bird_vy == FLAP_SPEED


def test_bird_cannot_leave_through_the_top(game):
    game.bird.y = 1
    game.flap()
    game.step(STEP)
    assert game.bird.y == 0
    assert not game.game_over


def test_hitting_the_ground_ends_the_game(game):
    game.bird.y = HEIGHT - BIRD_HEIGHT - 1
    game.bird_vy = 400
    game.step(STEP)
    assert game.game_over


@pytest.mark.parametrize(
    "bird_y, crashes",
    [
        (200 - BIRD_HEIGHT, True),  # in the top pipe
        (200 + PIPE_GAP / 2, False),  # in the gap
        (200 + PIPE_GAP, True),  # in the bottom pipe
    ],
)
def test_only_the_gap_is_safe(game, bird_y, crashes):
    game.pipes = [Pipe(BIRD_X, gap_top=200)]
    game.bird.y = bird_y
    game.step(STEP)
    assert game.game_over == crashes


def test_each_pipe_scores_once(game):
    game.pipes = [Pipe(BIRD_X - PIPE_WIDTH, gap_top=200)]
    game.step(STEP)
    game.step(STEP)
    assert game.score == 1


def test_pipes_are_evenly_spaced_and_old_ones_are_dropped(game):
    for _ in range(200):
        game.scroll(25)
        gaps = [b.x - a.x for a, b in zip(game.pipes, game.pipes[1:])]
        assert gaps == pytest.approx([PIPE_SPACING] * len(gaps))
        assert game.pipes[0].right >= 0
        assert game.pipes[-1].x > WIDTH - PIPE_SPACING
    assert len(game.pipes) <= 4


def test_both_pipes_are_always_long_enough_to_see():
    for _ in range(200):
        top, bottom = make_pipe(0).boxes
        assert top.height >= SHORTEST_PIPE
        assert bottom.height >= SHORTEST_PIPE
