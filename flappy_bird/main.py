"""The window, the drawing and the keyboard. Run with: uv run flappy_bird/main.py"""

from enum import Enum, auto

import pygame

from best_score import load_best_score, save_best_score
from game import HEIGHT, WIDTH, Game

GROUND_HEIGHT = 80
FPS = 60  # how often we draw
SECONDS_PER_STEP = 1 / 120
MAX_FRAME_TIME = 0.1  # seconds
RESTART_DELAY = 0.5  # seconds, so a late flap doesn't skip the game over screen

SKY = (24, 26, 32)
HILLS = (36, 40, 50)
GROUND = (70, 62, 52)
GROUND_STRIPE = (86, 77, 64)
PIPE = (80, 170, 90)
BIRD = (240, 200, 80)
CRASHED_BIRD = (225, 80, 80)
TEXT = (235, 235, 235)
OVERLAY = (0, 0, 0, 160)  # the fourth number is how solid it is, up to 255

HILL_WIDTH = 120
HILL_HEIGHTS = [90, 150, 60, 120, 180, 80]
HILL_SPEED = 0.25  # compared with the ground: slower things look further away
STRIPE_WIDTH = 40

FLAP_KEYS = (pygame.K_SPACE, pygame.K_UP, pygame.K_w)


class State(Enum):
    START = auto()
    PLAYING = auto()
    PAUSED = auto()
    GAME_OVER = auto()


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT + GROUND_HEIGHT))
    pygame.display.set_caption("Flappy Bird")
    clock = pygame.time.Clock()
    big_font = pygame.font.Font(None, 72)
    small_font = pygame.font.Font(None, 32)

    game = Game()
    best_score = load_best_score()
    state = State.START
    unused_time = 0.0
    time_since_crash = 0.0
    running = True

    while running:
        # The cap stops the bird leaping ahead if the window freezes for a moment.
        frame_time = min(clock.tick(FPS) / 1000, MAX_FRAME_TIME)

        # 1. Input
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key in FLAP_KEYS:
                    if state == State.GAME_OVER and time_since_crash >= RESTART_DELAY:
                        game = Game()
                        state = State.START
                    elif state == State.START:
                        unused_time = 0.0
                        state = State.PLAYING
                        game.flap()
                    elif state == State.PLAYING:
                        game.flap()
                elif event.key == pygame.K_p and state == State.PLAYING:
                    state = State.PAUSED
                elif event.key == pygame.K_p and state == State.PAUSED:
                    state = State.PLAYING

        # 2. Update: save up time, and use it in equal steps.
        if state == State.PLAYING:
            unused_time += frame_time
            while unused_time >= SECONDS_PER_STEP:
                unused_time -= SECONDS_PER_STEP
                game.step(SECONDS_PER_STEP)
            if game.score > best_score:
                best_score = game.score
                save_best_score(best_score)
            if game.game_over:
                time_since_crash = 0.0
                state = State.GAME_OVER
        elif state == State.GAME_OVER:
            time_since_crash += frame_time

        # 3. Draw
        draw_world(screen, game)
        if state == State.START:
            draw_message(screen, big_font, small_font, "Flappy Bird", "Press Space to flap")
        elif state == State.PAUSED:
            draw_message(screen, big_font, small_font, "Paused", "Press P to carry on")
        elif state == State.GAME_OVER:
            draw_message(screen, big_font, small_font, "Game over", "Press Space to try again")
        draw_text(screen, big_font, str(game.score), (WIDTH // 2, 50))
        draw_text(screen, small_font, f"Best: {best_score}", (WIDTH // 2, HEIGHT + 40))
        pygame.display.flip()

    pygame.quit()


def draw_world(screen, game):
    """Draw from the back to the front, so nearer things cover further ones."""
    screen.fill(SKY)
    draw_hills(screen, game.distance * HILL_SPEED)
    for pipe in game.pipes:
        for box in pipe.boxes:
            draw_box(screen, box, PIPE)
    draw_ground(screen, game.distance)
    draw_box(screen, game.bird, CRASHED_BIRD if game.game_over else BIRD)


def draw_hills(screen, distance):
    # Start with the hill at the left edge, and draw just enough to cover the screen.
    first = int(distance // HILL_WIDTH)
    for i in range(first, first + WIDTH // HILL_WIDTH + 2):
        height = HILL_HEIGHTS[i % len(HILL_HEIGHTS)]
        x = round(i * HILL_WIDTH - distance)
        pygame.draw.rect(screen, HILLS, (x, HEIGHT - height, HILL_WIDTH, height))


def draw_ground(screen, distance):
    pygame.draw.rect(screen, GROUND, (0, HEIGHT, WIDTH, GROUND_HEIGHT))
    offset = distance % (STRIPE_WIDTH * 2)
    for x in range(0, WIDTH + STRIPE_WIDTH * 2, STRIPE_WIDTH * 2):
        pygame.draw.rect(screen, GROUND_STRIPE, (round(x - offset), HEIGHT, STRIPE_WIDTH, 12))


def draw_box(screen, box, color):
    # The rules keep exact positions such as 100.4, but pixels are whole numbers.
    rect = (round(box.x), round(box.y), round(box.width), round(box.height))
    pygame.draw.rect(screen, color, rect)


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
