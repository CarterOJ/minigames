import pytest

from art import FIREFLY, MOTH_FRAMES, SWARMS
from game import (
    DUST_SIZE,
    FULL_BRIGHTNESS,
    LANTERN_COUNT,
    LANTERN_Y,
    MOTH_HEIGHT,
    MOTH_WIDTH,
    PLAYER_WIDTH,
    POINTS_PER_MOTH,
    SPARK_COOLDOWN,
    START_LIVES,
    WIDTH,
    Box,
    Game,
)

STEP = 1 / 120


@pytest.fixture
def game():
    """A game where no moth drops dust, so nothing random gets in the way."""
    game = Game()
    game.dust_wait = 1000
    return game


def dust_on(box):
    return Box(box.x + 5, box.y + 5, DUST_SIZE, DUST_SIZE)


def test_player_stops_at_the_edges(game):
    for _ in range(300):
        game.step(STEP, 1, False)
    assert game.player.x == WIDTH - PLAYER_WIDTH


def test_holding_shoot_waits_between_sparks(game):
    game.step(STEP, 0, True)
    game.step(STEP, 0, True)
    assert len(game.sparks) == 1
    for _ in range(int(SPARK_COOLDOWN / STEP) + 1):
        game.step(STEP, 0, True)
    assert len(game.sparks) == 2


def test_swarm_keeps_its_shape_as_it_moves(game):
    first, last = game.moths[0], game.moths[-1]
    before = (last.x - first.x, last.y - first.y)
    start_y = first.y
    for _ in range(200):
        game.step(STEP, 0, False)
    assert (last.x - first.x, last.y - first.y) == pytest.approx(before)
    assert first.y > start_y


def test_swarm_never_leaves_the_sides(game):
    for _ in range(120 * 15):
        game.step(STEP, 0, False)
        assert all(0 <= moth.x <= WIDTH - MOTH_WIDTH for moth in game.moths)


def test_spark_removes_one_moth_and_scores(game):
    count = len(game.moths)
    moth = game.moths[0]
    game.sparks = [Box(moth.x + 10, moth.y + 5, 4, 12)]
    game.hit_moths()
    assert len(game.moths) == count - 1
    assert game.sparks == []
    assert game.score == POINTS_PER_MOTH


def test_dust_dims_a_lantern_and_then_puts_it_out(game):
    lantern = game.lanterns[0]
    for _ in range(FULL_BRIGHTNESS):
        assert lantern in game.lanterns
        game.dust = [dust_on(lantern)]
        game.hit_lanterns()
    assert len(game.lanterns) == LANTERN_COUNT - 1


def test_player_is_safe_for_a_moment_after_a_hit(game):
    game.dust = [dust_on(game.player)]
    game.hit_player(STEP)
    game.hit_player(STEP)
    assert game.lives == START_LIVES - 1


def test_clearing_a_wave_starts_a_faster_one_with_fresh_lanterns(game):
    game.moths = game.moths[:1]
    game.lanterns = game.lanterns[:1]
    moth = game.moths[0]
    game.sparks = [Box(moth.x + 10, moth.y + 10, 4, 12)]
    game.step(STEP, 0, False)
    assert game.wave == 1
    assert game.pace > 1
    assert game.moths
    assert len(game.lanterns) == LANTERN_COUNT


def test_three_ways_to_lose():
    no_lives, no_lanterns, moths_arrive = Game(), Game(), Game()
    assert not no_lives.game_over
    no_lives.lives = 0
    no_lanterns.lanterns = []
    moths_arrive.moths[0].y = LANTERN_Y - MOTH_HEIGHT
    assert no_lives.game_over and no_lanterns.game_over and moths_arrive.game_over


def test_every_picture_and_swarm_has_even_rows():
    for picture in [FIREFLY, *MOTH_FRAMES, *SWARMS]:
        assert len({len(line) for line in picture}) == 1
