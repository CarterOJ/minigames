"""The window, the drawing and the keyboard. Run with: uv run tumbleglass/main.py"""

from enum import Enum, auto

import pygame

from best_score import load_best_score, save_best_score
from game import COLUMNS, ROWS, Game

CELL_SIZE = 40  # pixels
MARGIN = 20
BOARD_WIDTH = COLUMNS * CELL_SIZE
BOARD_HEIGHT = ROWS * CELL_SIZE
PANEL_WIDTH = 200
WINDOW_WIDTH = MARGIN + BOARD_WIDTH + PANEL_WIDTH
WINDOW_HEIGHT = MARGIN * 2 + BOARD_HEIGHT

FPS = 60  # how often we draw
MAX_FRAME_TIME = 0.1  # seconds
RESTART_DELAY = 0.5  # seconds, so a late drop doesn't skip the game over screen
REPEAT_DELAY = 0.18  # seconds a direction is held before it starts repeating
REPEAT_WAIT = 0.05  # seconds between repeats

FRAME = (58, 50, 64)
BACKGROUND = (28, 25, 36)
# Each color of glass has a darker and a lighter half.
GLASS = [
    ((176, 58, 82), (214, 96, 112)),  # ruby
    ((40, 122, 140), (82, 168, 180)),  # teal
    ((204, 142, 46), (238, 186, 92)),  # amber
    ((112, 82, 168), (152, 124, 206)),  # violet
]
SHATTER = (250, 245, 235)
LANDING = (120, 112, 134)
TEXT = (235, 235, 235)
OVERLAY = (0, 0, 0, 160)  # the fourth number is how solid it is, up to 255

LEFT_KEYS = (pygame.K_LEFT, pygame.K_a)
RIGHT_KEYS = (pygame.K_RIGHT, pygame.K_d)
ROTATE_KEYS = (pygame.K_UP, pygame.K_w)


class State(Enum):
    START = auto()
    PLAYING = auto()
    PAUSED = auto()
    GAME_OVER = auto()


def main():
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Tumbleglass")
    clock = pygame.time.Clock()
    big_font = pygame.font.Font(None, 60)
    small_font = pygame.font.Font(None, 30)
    board = screen.subsurface((MARGIN, MARGIN, BOARD_WIDTH, BOARD_HEIGHT))

    game = Game()
    best_score = load_best_score()
    state = State.START
    time_since_loss = 0.0
    held_time = 0.0
    running = True

    while running:
        frame_time = min(clock.tick(FPS) / 1000, MAX_FRAME_TIME)

        # 1. Input: a press moves the piece once, right away.
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                can_start = state == State.START or (
                    state == State.GAME_OVER and time_since_loss >= RESTART_DELAY
                )
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_SPACE and can_start:
                    game = Game()
                    state = State.PLAYING
                elif event.key == pygame.K_p and state == State.PLAYING:
                    state = State.PAUSED
                elif event.key == pygame.K_p and state == State.PAUSED:
                    state = State.PLAYING
                elif state == State.PLAYING:
                    if event.key in LEFT_KEYS + RIGHT_KEYS:
                        game.move(-1 if event.key in LEFT_KEYS else 1)
                        held_time = -REPEAT_DELAY
                    elif event.key in ROTATE_KEYS:
                        game.rotate()
                    elif event.key == pygame.K_SPACE:
                        game.drop()

        # 2. Update
        if state == State.PLAYING:
            keys = pygame.key.get_pressed()
            # Holding a direction moves again and again, after a short delay.
            direction = held_direction(keys)
            held_time = held_time + frame_time if direction else -REPEAT_DELAY
            while held_time >= REPEAT_WAIT:
                held_time -= REPEAT_WAIT
                game.move(direction)

            game.step(frame_time, fast=keys[pygame.K_DOWN] or keys[pygame.K_s])
            if game.score > best_score:
                best_score = game.score
                save_best_score(best_score)
            if game.game_over:
                time_since_loss = 0.0
                state = State.GAME_OVER
        elif state == State.GAME_OVER:
            time_since_loss += frame_time

        # 3. Draw
        screen.fill(FRAME)
        draw_board(board, game)
        draw_panel(screen, small_font, game, best_score)
        if state == State.START:
            draw_message(board, big_font, small_font, "Tumbleglass", "Press Space to start")
        elif state == State.PAUSED:
            draw_message(board, big_font, small_font, "Paused", "Press P to carry on")
        elif state == State.GAME_OVER:
            draw_message(board, big_font, small_font, "Game over", "Press Space to play again")
        elif game.chain > 1:
            draw_text(board, big_font, f"Chain x{game.chain}", (BOARD_WIDTH // 2, 60))
        pygame.display.flip()

    pygame.quit()


def held_direction(keys):
    """Return -1 (left), 1 (right), or 0 for neither or both."""
    left = any(keys[key] for key in LEFT_KEYS)
    right = any(keys[key] for key in RIGHT_KEYS)
    return int(right) - int(left)


def draw_board(board, game):
    board.fill(BACKGROUND)
    for cell, color in game.board.items():
        if cell in game.shattering:
            pygame.draw.rect(board, SHATTER, tile_rect(cell))
        else:
            draw_tile(board, tile_rect(cell), color)
    if game.piece:
        for cell in game.landing_piece().cells():
            pygame.draw.rect(board, LANDING, tile_rect(cell), width=2)
        for cell, (_, color) in zip(game.piece.cells(), game.piece.tiles):
            draw_tile(board, tile_rect(cell), color)


def tile_rect(cell):
    x, y = cell
    # A little smaller than the cell, so the dark gaps look like the lead in a window.
    return pygame.Rect(x * CELL_SIZE + 2, y * CELL_SIZE + 2, CELL_SIZE - 4, CELL_SIZE - 4)


def draw_tile(surface, rect, color):
    dark, light = GLASS[color]
    pygame.draw.rect(surface, dark, rect)
    corners = [rect.topleft, (rect.right - 1, rect.top), (rect.left, rect.bottom - 1)]
    pygame.draw.polygon(surface, light, corners)


def draw_panel(screen, font, game, best_score):
    center_x = WINDOW_WIDTH - PANEL_WIDTH // 2
    draw_text(screen, font, "Next", (center_x, 40))
    rects = [tile_rect(cell) for cell, _ in game.next_piece.tiles]
    middle = rects[0].unionall(rects[1:]).center
    for rect, (_, color) in zip(rects, game.next_piece.tiles):
        draw_tile(screen, rect.move(center_x - middle[0], 140 - middle[1]), color)
    labels = (("Score", game.score), ("Best", best_score), ("Level", game.level))
    for i, (label, value) in enumerate(labels):
        draw_text(screen, font, label, (center_x, 270 + i * 90))
        draw_text(screen, font, str(value), (center_x, 300 + i * 90))


def draw_text(surface, font, text, center):
    image = font.render(text, True, TEXT)
    surface.blit(image, image.get_rect(center=center))


def draw_message(board, big_font, small_font, title, hint):
    """Dim the board and write a title with a smaller hint under it."""
    overlay = pygame.Surface(board.get_size(), pygame.SRCALPHA)
    overlay.fill(OVERLAY)
    board.blit(overlay, (0, 0))
    draw_text(board, big_font, title, (BOARD_WIDTH // 2, BOARD_HEIGHT // 3 - 30))
    draw_text(board, small_font, hint, (BOARD_WIDTH // 2, BOARD_HEIGHT // 3 + 20))


if __name__ == "__main__":
    main()
