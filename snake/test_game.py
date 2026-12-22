from collections import deque

from game import DOWN, GRID_SIZE, LEFT, RIGHT, START_SPEED, TOP_SPEED, UP, Game


def test_step_moves_the_whole_snake_one_cell():
    game = Game()
    game.food = (0, 0)
    game.step()
    assert list(game.snake) == [(11, 10), (10, 10), (9, 10)]


def test_reversing_is_ignored():
    game = Game()
    game.turn(LEFT)
    game.step()
    assert game.direction == RIGHT


def test_two_quick_turns_happen_on_separate_steps():
    game = Game()
    game.turn(UP)
    game.turn(LEFT)
    game.step()
    assert game.snake[0] == (10, 9)
    game.step()
    assert game.snake[0] == (9, 9)


def test_queued_turn_cannot_reverse_the_one_before_it():
    game = Game()
    game.turn(UP)
    game.turn(DOWN)
    game.step()
    game.step()
    assert game.direction == UP


def test_only_two_turns_are_remembered():
    game = Game()
    game.turn(UP)
    game.turn(LEFT)
    game.turn(DOWN)
    assert list(game.queued_turns) == [UP, LEFT]


def test_eating_grows_the_snake_and_places_new_food():
    game = Game()
    game.food = (11, 10)
    game.step()
    assert list(game.snake) == [(11, 10), (10, 10), (9, 10), (8, 10)]
    assert game.food not in game.snake


def test_hitting_a_wall_ends_the_game():
    game = Game()
    game.food = (0, 0)
    game.snake = deque([(GRID_SIZE - 1, 10), (GRID_SIZE - 2, 10)])
    game.step()
    assert game.game_over
    assert game.snake[0] == (GRID_SIZE - 1, 10)


def test_hitting_yourself_ends_the_game():
    game = Game()
    game.food = (0, 0)
    # Heading right, with its own body in the next cell and more tail after that.
    game.snake = deque([(5, 5), (5, 6), (6, 6), (6, 5), (6, 4)])
    game.step()
    assert game.game_over


def test_moving_into_the_cell_the_tail_is_leaving_is_safe():
    game = Game()
    game.food = (0, 0)
    game.snake = deque([(5, 5), (5, 6), (6, 6), (6, 5)])
    game.step()
    assert not game.game_over
    assert game.snake[0] == (6, 5)


def test_nothing_moves_after_game_over():
    game = Game()
    game.game_over = True
    before = list(game.snake)
    game.step()
    assert list(game.snake) == before


def test_filling_the_board_ends_the_game_with_no_food_left():
    game = Game()
    cells = [(x, y) for y in range(GRID_SIZE) for x in range(GRID_SIZE)]
    # Every cell but the top right corner, with the head just left of it.
    corner = (GRID_SIZE - 1, 0)
    head = (GRID_SIZE - 2, 0)
    game.snake = deque([head] + [c for c in cells if c not in (corner, head)])
    game.food = corner
    game.step()
    assert len(game.snake) == GRID_SIZE * GRID_SIZE
    assert game.food is None
    assert game.won
    assert game.game_over


def test_each_food_scores_one_point():
    game = Game()
    assert game.score == 0
    game.food = (11, 10)
    game.step()
    assert game.score == 1


def test_speed_rises_with_the_score_up_to_a_limit():
    game = Game()
    assert game.moves_per_second == START_SPEED
    game.score = 1
    assert START_SPEED < game.moves_per_second < TOP_SPEED
    game.score = 1000
    assert game.moves_per_second == TOP_SPEED


def test_crashing_is_not_a_win():
    game = Game()
    game.food = (0, 0)
    for _ in range(GRID_SIZE):
        game.step()
    assert game.game_over
    assert not game.won
