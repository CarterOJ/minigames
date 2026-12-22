"""The window, the drawing and the keyboard. Run with: uv run pong/main.py"""

from enum import Enum, auto

import pygame

from game import HEIGHT, WIDTH, Game

FPS = 60  # how often we draw
SECONDS_PER_STEP = 1 / 120  # small steps, so a fast ball can't skip past a paddle
MAX_FRAME_TIME = 0.1  # seconds

BACKGROUND = (24, 26, 32)
CENTER_LINE = (60, 64, 76)
PLAYER = (150, 230, 130)
COMPUTER = (225, 80, 80)
BALL = (235, 235, 235)
TEXT = (235, 235, 235)
OVERLAY = (0, 0, 0, 160)  # the fourth number is how solid it is, up to 255


class State(Enum):
    START = auto()
    PLAYING = auto()
    PAUSED = auto()
    GAME_OVER = auto()


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Pong")
    clock = pygame.time.Clock()
    big_font = pygame.font.Font(None, 72)
    small_font = pygame.font.Font(None, 32)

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
        draw_game(screen, big_font, game)
        if state == State.START:
            draw_message(screen, big_font, small_font, "Pong", "Press Space to start")
        elif state == State.PAUSED:
            draw_message(screen, big_font, small_font, "Paused", "Press P to carry on")
        elif state == State.GAME_OVER:
            title = "You win!" if game.player_won else "Computer wins"
            draw_message(screen, big_font, small_font, title, "Press Space to play again")
        pygame.display.flip()

    pygame.quit()


def held_direction(keys):
    """Return -1 (up), 1 (down), or 0 for neither or both."""
    up = keys[pygame.K_UP] or keys[pygame.K_w]
    down = keys[pygame.K_DOWN] or keys[pygame.K_s]
    return int(down) - int(up)


def draw_game(screen, font, game):
    screen.fill(BACKGROUND)
    for y in range(10, HEIGHT, 40):
        pygame.draw.rect(screen, CENTER_LINE, (WIDTH // 2 - 2, y, 4, 20))
    draw_text(screen, font, str(game.player_score), (WIDTH // 4, 50))
    draw_text(screen, font, str(game.computer_score), (WIDTH * 3 // 4, 50))
    draw_box(screen, game.player, PLAYER)
    draw_box(screen, game.computer, COMPUTER)
    if not game.game_over:
        draw_box(screen, game.ball, BALL)


def draw_box(screen, box, color):
    # The rules keep exact positions such as 100.4, but pixels are whole numbers.
    pygame.draw.rect(screen, color, (round(box.x), round(box.y), box.width, box.height))


def draw_text(screen, font, text, center):
    image = font.render(text, True, TEXT)
    screen.blit(image, image.get_rect(center=center))


def draw_message(screen, big_font, small_font, title, hint):
    """Dim the screen and write a title with a smaller hint under it."""
    overlay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
    overlay.fill(OVERLAY)
    screen.blit(overlay, (0, 0))
    draw_text(screen, big_font, title, (WIDTH // 2, HEIGHT // 3 - 30))
    draw_text(screen, small_font, hint, (WIDTH // 2, HEIGHT // 3 + 30))


if __name__ == "__main__":
    main()
