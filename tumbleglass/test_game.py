import pytest

from game import (
    COLUMNS,
    GROUP_SIZE,
    POINTS_PER_TILE,
    ROWS,
    SHAPES,
    SHATTER_TIME,
    START_FALL_WAIT,
    TILES_PER_LEVEL,
    Game,
    Piece,
    find_groups,
)

FLOOR = ROWS - 1
BAR = [((-1, 0), 0), ((0, 0), 1), ((1, 0), 0)]


@pytest.fixture
def game():
    game = Game()
    game.piece = Piece(4, 5, BAR)
    return game


def test_four_turns_bring_a_piece_back():
    piece = Piece(4, 5, BAR)
    assert set(piece.rotated().cells()) == {(4, 4), (4, 5), (4, 6)}
    assert piece.rotated().rotated().rotated().rotated() == piece


def test_piece_stops_at_the_walls(game):
    for _ in range(COLUMNS):
        game.move(-1)
    assert min(x for x, _ in game.piece.cells()) == 0


def test_turning_next_to_a_wall_nudges_the_piece_away(game):
    game.piece = Piece(0, 5, BAR).rotated()
    game.rotate()
    assert {x for x, _ in game.piece.cells()} == {0, 1, 2}


def test_piece_falls_after_the_wait(game):
    game.step(START_FALL_WAIT / 2)
    assert game.piece.y == 5
    game.step(START_FALL_WAIT / 2)
    assert game.piece.y == 6


def test_landed_tiles_tumble_separately(game):
    game.board = {(3, FLOOR): 2}
    game.drop()
    # The left tile rests on the one already there, and the others reach the floor.
    assert game.board == {(3, FLOOR): 2, (3, FLOOR - 1): 0, (4, FLOOR): 1, (5, FLOOR): 0}


def test_only_big_enough_groups_of_one_color_are_found():
    row = {(x, FLOOR): 0 for x in range(GROUP_SIZE)}
    assert find_groups(row) == set(row)
    assert find_groups({**row, (2, FLOOR): 1}) == set()


def test_corners_do_not_connect():
    assert find_groups({(x, x): 0 for x in range(GROUP_SIZE)}) == set()


def test_shattering_can_set_off_a_chain(game):
    # Color 0 fills the floor. Color 1 is split until the floor shatters under it.
    game.board = {(x, FLOOR): 0 for x in range(GROUP_SIZE)}
    game.board |= {(4, FLOOR - 1): 1}
    game.board |= {(x, FLOOR): 1 for x in range(GROUP_SIZE, GROUP_SIZE + 4)}
    game.piece = None
    game.look_for_groups()
    assert game.chain == 1
    game.step(SHATTER_TIME)
    assert game.chain == 2
    game.step(SHATTER_TIME)
    assert game.board == {}
    assert game.score == 5 * POINTS_PER_TILE + 5 * POINTS_PER_TILE * 2


def test_level_rises_and_pieces_fall_faster(game):
    slow = game.fall_wait
    game.tiles_shattered = TILES_PER_LEVEL
    assert game.level == 2
    assert game.fall_wait < slow


def test_every_shape_comes_up_once_per_bag():
    game = Game()
    game.bag = []
    drawn = [sorted(cell for cell, _ in game.draw_piece().tiles) for _ in SHAPES]
    assert sorted(drawn) == sorted(sorted(shape) for shape in SHAPES)


def test_no_room_for_the_next_piece_ends_the_game(game):
    game.board = {(x, y): (x + y) % 2 for x in range(COLUMNS) for y in range(1, ROWS)}
    game.start_next_piece()
    assert game.game_over


def test_nothing_moves_while_glass_is_shattering(game):
    game.piece = None
    game.shattering = {(0, FLOOR)}
    game.move(1)
    game.rotate()
    game.drop()
    assert game.piece is None
