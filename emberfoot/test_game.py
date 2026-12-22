import pytest

from game import (
    EARLY_JUMP_TIME,
    LATE_JUMP_TIME,
    PLAYER_HEIGHT,
    PLAYER_WIDTH,
    RUN_SPEED,
    TILE,
    TOP_FALL_SPEED,
    Box,
    Game,
    Wisp,
)
from levels import LEVELS

STEP = 1 / 120
FLOOR_ROW = 10


@pytest.fixture
def game():
    """The player standing on a long flat floor with nothing else around."""
    game = Game()
    game.solid = {(column, FLOOR_ROW) for column in range(30)}
    game.water, game.sparks, game.wisps = [], [], []
    game.hearth = Box(-100, -100, TILE, TILE)
    game.start = (200, FLOOR_ROW * TILE - PLAYER_HEIGHT)
    game.place_player()
    steps(game, 2)
    return game


def steps(game, count, direction=0, holding_jump=False):
    for _ in range(count):
        game.step(STEP, direction, holding_jump)


def highest_point(game, holding_steps):
    game.press_jump()
    highest = game.player.y
    for i in range(120):
        game.step(STEP, 0, i < holding_steps)
        highest = min(highest, game.player.y)
    return highest


def test_standing_still_stays_on_the_floor(game):
    steps(game, 60)
    assert game.player.y == FLOOR_ROW * TILE - PLAYER_HEIGHT


def test_running_builds_up_to_full_speed(game):
    steps(game, 1, direction=1)
    assert 0 < game.vx < RUN_SPEED
    steps(game, 60, direction=1)
    assert game.vx == RUN_SPEED


def test_wall_stops_the_player(game):
    game.solid.add((8, FLOOR_ROW - 1))
    steps(game, 120, direction=1)
    assert game.player.x == 8 * TILE - PLAYER_WIDTH


def test_holding_jump_goes_higher_than_tapping_it(game):
    tapped = highest_point(game, holding_steps=3)
    held = highest_point(game, holding_steps=60)
    assert held < tapped


def test_bumping_the_ceiling_stops_the_rise(game):
    game.solid |= {(column, FLOOR_ROW - 3) for column in range(30)}
    assert highest_point(game, holding_steps=60) >= (FLOOR_ROW - 2) * TILE


def test_cannot_jump_again_in_the_air(game):
    game.press_jump()
    steps(game, 20, holding_jump=True)
    speed = game.vy
    game.press_jump()
    steps(game, 1, holding_jump=True)
    assert game.vy > speed


def test_can_still_jump_just_after_leaving_a_ledge(game):
    game.solid = set()
    steps(game, int(LATE_JUMP_TIME / STEP) - 2)
    game.press_jump()
    steps(game, 1, holding_jump=True)
    assert game.vy < 0


def test_jump_pressed_just_before_landing_still_counts(game):
    game.late_jump = 0
    game.player.y -= 2
    game.press_jump()
    steps(game, int(EARLY_JUMP_TIME / STEP) - 1, holding_jump=True)
    assert game.vy < 0


def test_water_sends_the_player_back_to_the_start(game):
    game.water = [Box(game.player.x, game.player.y, TILE, TILE)]
    game.player.x += 5
    steps(game, 1)
    assert game.falls == 1
    assert (game.player.x, game.player.y) == game.start


def test_spark_is_collected_once(game):
    game.sparks = [Box(game.player.x, game.player.y, 14, 14)]
    steps(game, 2)
    assert game.sparks_found == 1
    assert game.sparks == []


def test_wisp_turns_back_at_walls_and_ledges(game):
    game.solid = {(column, FLOOR_ROW) for column in range(10, 15)} | {(14, FLOOR_ROW - 1)}
    wisp = Wisp(11 * TILE, FLOOR_ROW * TILE - 30, 28, 28)
    game.wisps = [wisp]
    seen = []
    for _ in range(1200):
        game.move_wisp(wisp, STEP)
        seen.append(wisp.x)
    assert 10 * TILE - 1 <= min(seen) < 10 * TILE + 1
    assert 14 * TILE - 1 < max(seen) + wisp.width <= 14 * TILE + 1


def test_hearth_leads_to_the_next_level_and_the_last_one_wins():
    game = Game()
    for index in range(len(LEVELS)):
        assert game.level_index == index
        game.player.x, game.player.y = game.hearth.x, game.hearth.y
        game.touch_things()
    assert game.won


def test_every_level_has_one_start_and_one_hearth_and_even_rows():
    for level in LEVELS:
        text = "".join(level)
        assert text.count("S") == text.count("H") == 1
        assert len({len(row) for row in level}) == 1


def test_falling_cannot_skip_through_a_tile():
    assert TOP_FALL_SPEED * STEP < TILE
