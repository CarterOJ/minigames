"""The window, the drawing and the keyboard. Run with: uv run moth_swarm/main.py"""

from enum import Enum, auto

import pygame

from art import FIREFLY, MOTH_FRAMES
from best_score import load_best_score, save_best_score
from game import HEIGHT, WIDTH, Game

SCORE_BAR_HEIGHT = 50
FPS = 60  # how often we draw
SECONDS_PER_STEP = 1 / 120
MAX_FRAME_TIME = 0.1  # seconds
RESTART_DELAY = 0.5  # seconds, so mashing Space doesn't skip the game over screen

PIXEL_SIZE = 4  # each character in a picture becomes a square this big
FLAP_TIME = 0.3  # seconds each moth picture is shown for
BLINK_TIME = 0.1

BACKGROUND = (20, 22, 38)
SCORE_BAR = (34, 37, 58)
FIREFLY_BODY = (150, 200, 190)
GLOW = (250, 230, 120)
DUST = (200, 170, 220)
MOTH_BODY = (240, 230, 210)
MOTH_COLORS = [(214, 180, 140), (190, 150, 190), (150, 165, 205), (205, 135, 125)]
LANTERN_FRAME = (90, 80, 70)
LANTERN_LIGHT = [(110, 75, 40), (190, 130, 50), (255, 200, 90)]  # dimmest first
TEXT = (235, 235, 235)
OVERLAY = (0, 0, 0, 160)  # the fourth number is how solid it is, up to 255


class State(Enum):
    START = auto()
    PLAYING = auto()
    PAUSED = auto()
    GAME_OVER = auto()


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, SCORE_BAR_HEIGHT + HEIGHT))
    pygame.display.set_caption("Moth Swarm")
    clock = pygame.time.Clock()
    big_font = pygame.font.Font(None, 72)
    small_font = pygame.font.Font(None, 32)
    board = screen.subsurface((0, SCORE_BAR_HEIGHT, WIDTH, HEIGHT))

    # Build each picture once and reuse it, instead of redrawing its squares every frame.
    firefly = make_sprite(FIREFLY, FIREFLY_BODY, GLOW)
    moths = [[make_sprite(f, color, MOTH_BODY) for f in MOTH_FRAMES] for color in MOTH_COLORS]

    game = Game()
    best_score = load_best_score()
    state = State.START
    unused_time = 0.0
    time_since_loss = 0.0
    running = True

    while running:
        # The cap stops everything leaping ahead if the window freezes for a moment.
        frame_time = min(clock.tick(FPS) / 1000, MAX_FRAME_TIME)

        # 1. Input: events are for keys that do something once, when pressed.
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
                    unused_time = 0.0
                    state = State.PLAYING
                elif event.key == pygame.K_p and state == State.PLAYING:
                    state = State.PAUSED
                elif event.key == pygame.K_p and state == State.PAUSED:
                    state = State.PLAYING

        # 2. Update: save up time, and use it in equal steps.
        if state == State.PLAYING:
            keys = pygame.key.get_pressed()
            unused_time += frame_time
            while unused_time >= SECONDS_PER_STEP:
                unused_time -= SECONDS_PER_STEP
                game.step(SECONDS_PER_STEP, held_direction(keys), keys[pygame.K_SPACE])
            if game.score > best_score:
                best_score = game.score
                save_best_score(best_score)
            if game.game_over:
                time_since_loss = 0.0
                state = State.GAME_OVER
        elif state == State.GAME_OVER:
            time_since_loss += frame_time

        # 3. Draw
        draw_score_bar(screen, small_font, game, best_score)
        draw_board(board, game, firefly, moths)
        if state == State.START:
            draw_message(board, big_font, small_font, "Moth Swarm", "Press Space to start")
        elif state == State.PAUSED:
            draw_message(board, big_font, small_font, "Paused", "Press P to carry on")
        elif state == State.GAME_OVER:
            title = "Out of lives" if game.lives == 0 else "The lanterns are lost"
            draw_message(board, big_font, small_font, title, "Press Space to play again")
        pygame.display.flip()

    pygame.quit()


def held_direction(keys):
    """Return -1 (left), 1 (right), or 0 for neither or both."""
    left = keys[pygame.K_LEFT] or keys[pygame.K_a]
    right = keys[pygame.K_RIGHT] or keys[pygame.K_d]
    return int(right) - int(left)


def make_sprite(picture, color, glow_color):
    """Turn a text picture into an image with a see-through background."""
    size = (len(picture[0]) * PIXEL_SIZE, len(picture) * PIXEL_SIZE)
    sprite = pygame.Surface(size, pygame.SRCALPHA)
    colors = {"#": color, "o": glow_color}
    for y, line in enumerate(picture):
        for x, character in enumerate(line):
            if character in colors:
                square = (x * PIXEL_SIZE, y * PIXEL_SIZE, PIXEL_SIZE, PIXEL_SIZE)
                pygame.draw.rect(sprite, colors[character], square)
    return sprite


def draw_score_bar(screen, font, game, best_score):
    pygame.draw.rect(screen, SCORE_BAR, (0, 0, WIDTH, SCORE_BAR_HEIGHT))
    labels = (
        f"Score: {game.score}",
        f"Best: {best_score}",
        f"Wave {game.wave + 1}",
        f"Lives: {game.lives}",
    )
    for i, label in enumerate(labels):
        center_x = round((i + 0.5) * WIDTH / len(labels))
        draw_text(screen, font, label, (center_x, SCORE_BAR_HEIGHT // 2))


def draw_board(board, game, firefly, moths):
    board.fill(BACKGROUND)
    for lantern in game.lanterns:
        draw_lantern(board, lantern)
    frame = int(game.swarm_time / FLAP_TIME) % len(MOTH_FRAMES)
    for moth in game.moths:
        board.blit(moths[moth.row % len(moths)][frame], (round(moth.x), round(moth.y)))
    for spark in game.sparks:
        draw_box(board, spark, GLOW)
    for dust in game.dust:
        draw_box(board, dust, DUST)
    # Blink while safe, by skipping the drawing every other moment.
    if int(game.safe_time / BLINK_TIME) % 2 == 0:
        board.blit(firefly, (round(game.player.x), round(game.player.y)))


def draw_lantern(board, lantern):
    rect = pygame.Rect(round(lantern.x), round(lantern.y), lantern.width, lantern.height)
    pygame.draw.rect(board, LANTERN_FRAME, rect)
    pygame.draw.rect(board, LANTERN_LIGHT[lantern.brightness - 1], rect.inflate(-12, -12))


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
