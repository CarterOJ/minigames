"""The window, the drawing and the keyboard. Run with: uv run breakout/main.py"""

from enum import Enum, auto

import pygame

from game import HEIGHT, WIDTH, Game

SCORE_BAR_HEIGHT = 50
FPS = 60  # how often we draw
SECONDS_PER_STEP = 1 / 120  # small steps, so a fast ball can't skip past a brick
MAX_FRAME_TIME = 0.1  # seconds

BACKGROUND = (24, 26, 32)
SCORE_BAR = (38, 41, 50)
PADDLE = (150, 230, 130)
BALL = (235, 235, 235)
TEXT = (235, 235, 235)
TOUGH_OUTLINE = (235, 235, 235)
OVERLAY = (0, 0, 0, 160)  # the fourth number is how solid it is, up to 255
ROW_COLORS = [  # top row first, starting again if a level has more rows
    (225, 80, 80),
    (235, 140, 70),
    (235, 200, 80),
    (110, 190, 100),
    (80, 160, 220),
    (150, 110, 210),
]


class State(Enum):
    START = auto()
    PLAYING = auto()
    PAUSED = auto()
    GAME_OVER = auto()


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, SCORE_BAR_HEIGHT + HEIGHT))
    pygame.display.set_caption("Breakout")
    clock = pygame.time.Clock()
    big_font = pygame.font.Font(None, 72)
    small_font = pygame.font.Font(None, 32)

    # The board has its own (0, 0), so it can be drawn without knowing about the score bar.
    board = screen.subsurface((0, SCORE_BAR_HEIGHT, WIDTH, HEIGHT))

    game = Game()
    state = State.START
    unused_time = 0.0
    running = True

    while running:
        # The cap stops the ball leaping ahead if the window freezes for a moment.
        frame_time = min(clock.tick(FPS) / 1000, MAX_FRAME_TIME)

        # 1. Input: events are for keys that do something once, when pressed.
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_SPACE and state in (State.START, State.GAME_OVER):
                    game = Game()
                    unused_time = 0.0
                    state = State.PLAYING
                elif event.key == pygame.K_SPACE and state == State.PLAYING:
                    game.launch_ball()
                elif event.key == pygame.K_p and state == State.PLAYING:
                    state = State.PAUSED
                elif event.key == pygame.K_p and state == State.PAUSED:
                    state = State.PLAYING

        # 2. Update: save up time, and use it in equal steps.
        if state == State.PLAYING:
            direction = held_direction(pygame.key.get_pressed())
            unused_time += frame_time
            while unused_time >= SECONDS_PER_STEP:
                unused_time -= SECONDS_PER_STEP
                game.step(SECONDS_PER_STEP, direction)
            if game.game_over:
                state = State.GAME_OVER

        # 3. Draw
        draw_score_bar(screen, small_font, game)
        draw_board(board, game)
        if state == State.START:
            draw_message(board, big_font, small_font, "Breakout", "Press Space to start")
        elif state == State.PAUSED:
            draw_message(board, big_font, small_font, "Paused", "Press P to carry on")
        elif state == State.GAME_OVER:
            title = "You win!" if game.won else "Game over"
            draw_message(board, big_font, small_font, title, "Press Space to play again")
        elif not game.ball_launched:
            draw_text(board, small_font, "Press Space to launch", (WIDTH // 2, HEIGHT * 2 // 3))
        pygame.display.flip()

    pygame.quit()


def held_direction(keys):
    """Return -1 (left), 1 (right), or 0 for neither or both."""
    left = keys[pygame.K_LEFT] or keys[pygame.K_a]
    right = keys[pygame.K_RIGHT] or keys[pygame.K_d]
    return int(right) - int(left)


def draw_score_bar(screen, font, game):
    pygame.draw.rect(screen, SCORE_BAR, (0, 0, WIDTH, SCORE_BAR_HEIGHT))
    middle = SCORE_BAR_HEIGHT // 2
    draw_text(screen, font, f"Score: {game.score}", (100, middle))
    draw_text(screen, font, f"Level {game.level_index + 1}", (WIDTH // 2, middle))
    draw_text(screen, font, f"Lives: {game.lives}", (WIDTH - 100, middle))


def draw_board(board, game):
    board.fill(BACKGROUND)
    for brick in game.bricks:
        draw_brick(board, brick)
    draw_box(board, game.paddle, PADDLE)
    draw_box(board, game.ball, BALL)


def draw_brick(board, brick):
    # 2 pixels smaller than its space, so you can see the gaps between bricks.
    rect = pygame.Rect(brick.x + 1, brick.y + 1, brick.width - 2, brick.height - 2)
    pygame.draw.rect(board, ROW_COLORS[brick.row % len(ROW_COLORS)], rect)
    if brick.hits_left > 1:
        pygame.draw.rect(board, TOUGH_OUTLINE, rect, width=3)


def draw_box(board, box, color):
    # The rules keep exact positions such as 100.4, but pixels are whole numbers.
    pygame.draw.rect(board, color, (round(box.x), round(box.y), box.width, box.height))


def draw_text(surface, font, text, center):
    image = font.render(text, True, TEXT)
    surface.blit(image, image.get_rect(center=center))


def draw_message(board, big_font, small_font, title, hint):
    """Dim the board and write a title with a smaller hint under it."""
    overlay = pygame.Surface(board.get_size(), pygame.SRCALPHA)
    overlay.fill(OVERLAY)
    board.blit(overlay, (0, 0))
    draw_text(board, big_font, title, (WIDTH // 2, HEIGHT // 2 - 30))
    draw_text(board, small_font, hint, (WIDTH // 2, HEIGHT // 2 + 30))


if __name__ == "__main__":
    main()
