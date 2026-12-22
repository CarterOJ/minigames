"""The window, the drawing and the keyboard. Run with: uv run snake/main.py"""

from enum import Enum, auto

import pygame

from best_score import load_best_score, save_best_score
from game import DOWN, GRID_SIZE, LEFT, RIGHT, UP, Game

CELL_SIZE = 30  # pixels
BOARD_SIZE = GRID_SIZE * CELL_SIZE
SCORE_BAR_HEIGHT = 50
FPS = 60  # how often we draw
MAX_FRAME_TIME = 0.1  # seconds

BACKGROUND = (24, 26, 32)
SCORE_BAR = (38, 41, 50)
SNAKE_HEAD = (150, 230, 130)
SNAKE_BODY = (80, 170, 90)
CRASHED_HEAD = (240, 180, 60)
FOOD = (225, 80, 80)
TEXT = (235, 235, 235)
OVERLAY = (0, 0, 0, 160)  # the fourth number is how solid it is, up to 255

TURN_KEYS = {
    pygame.K_UP: UP,
    pygame.K_w: UP,
    pygame.K_DOWN: DOWN,
    pygame.K_s: DOWN,
    pygame.K_LEFT: LEFT,
    pygame.K_a: LEFT,
    pygame.K_RIGHT: RIGHT,
    pygame.K_d: RIGHT,
}


class State(Enum):
    START = auto()
    PLAYING = auto()
    PAUSED = auto()
    GAME_OVER = auto()


def main():
    pygame.init()
    screen = pygame.display.set_mode((BOARD_SIZE, SCORE_BAR_HEIGHT + BOARD_SIZE))
    pygame.display.set_caption("Snake")
    clock = pygame.time.Clock()
    big_font = pygame.font.Font(None, 72)
    small_font = pygame.font.Font(None, 32)

    game = Game()
    best_score = load_best_score()
    state = State.START
    time_since_move = 0.0
    running = True

    while running:
        # Wait until the next frame is due, and find out how long the last one took.
        # The cap stops the snake leaping ahead if the window freezes for a moment.
        frame_time = min(clock.tick(FPS) / 1000, MAX_FRAME_TIME)

        # 1. Input: what a key does depends on the state we are in.
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_SPACE and state in (State.START, State.GAME_OVER):
                    game = Game()
                    time_since_move = 0.0
                    state = State.PLAYING
                elif event.key == pygame.K_p and state == State.PLAYING:
                    state = State.PAUSED
                elif event.key == pygame.K_p and state == State.PAUSED:
                    state = State.PLAYING
                elif event.key in TURN_KEYS and state == State.PLAYING:
                    game.turn(TURN_KEYS[event.key])

        # 2. Update: save up time, and move whenever there is enough for a step.
        # Time only passes for the snake while we are playing.
        if state == State.PLAYING:
            time_since_move += frame_time
            while time_since_move >= 1 / game.moves_per_second:
                time_since_move -= 1 / game.moves_per_second
                game.step()
            # Save right away, so quitting mid-game doesn't lose a new best.
            if game.score > best_score:
                best_score = game.score
                save_best_score(best_score)
            if game.game_over:
                state = State.GAME_OVER

        # 3. Draw
        draw_score_bar(screen, small_font, game.score, best_score)
        # A subsurface is a window onto part of the screen with its own (0, 0),
        # so the board can be drawn without knowing about the score bar.
        board = screen.subsurface((0, SCORE_BAR_HEIGHT, BOARD_SIZE, BOARD_SIZE))
        draw_board(board, game)
        if state == State.START:
            draw_message(board, big_font, small_font, "Snake", "Press Space to start")
        elif state == State.PAUSED:
            draw_message(board, big_font, small_font, "Paused", "Press P to carry on")
        elif state == State.GAME_OVER:
            title = "You win!" if game.won else "Game over"
            draw_message(board, big_font, small_font, title, "Press Space to play again")
        pygame.display.flip()

    pygame.quit()


def draw_score_bar(screen, font, score, best_score):
    bar = pygame.Rect(0, 0, BOARD_SIZE, SCORE_BAR_HEIGHT)
    pygame.draw.rect(screen, SCORE_BAR, bar)
    score_text = font.render(f"Score: {score}", True, TEXT)
    best_text = font.render(f"Best: {best_score}", True, TEXT)
    screen.blit(score_text, score_text.get_rect(midleft=(16, bar.centery)))
    screen.blit(best_text, best_text.get_rect(midright=(bar.right - 16, bar.centery)))


def draw_board(board, game):
    board.fill(BACKGROUND)
    if game.food:
        draw_cell(board, game.food, FOOD)
    for cell in game.snake:
        draw_cell(board, cell, SNAKE_BODY)
    crashed = game.game_over and not game.won
    draw_cell(board, game.snake[0], CRASHED_HEAD if crashed else SNAKE_HEAD)


def draw_cell(board, cell, color):
    x, y = cell
    # 1 pixel smaller than the cell, so you can see the gaps between segments.
    pygame.draw.rect(board, color, (x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE - 1, CELL_SIZE - 1))


def draw_message(board, big_font, small_font, title, hint):
    """Dim the board and write a title with a smaller hint under it."""
    overlay = pygame.Surface(board.get_size(), pygame.SRCALPHA)
    overlay.fill(OVERLAY)
    board.blit(overlay, (0, 0))

    center_x = board.get_width() // 2
    center_y = board.get_height() // 3  # above the middle, where the snake starts
    title_text = big_font.render(title, True, TEXT)
    hint_text = small_font.render(hint, True, TEXT)
    board.blit(title_text, title_text.get_rect(center=(center_x, center_y - 30)))
    board.blit(hint_text, hint_text.get_rect(center=(center_x, center_y + 30)))


if __name__ == "__main__":
    main()
