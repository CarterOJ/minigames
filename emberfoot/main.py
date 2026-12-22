"""The window, the drawing and the keyboard. Run with: uv run emberfoot/main.py"""

from enum import Enum, auto

import pygame

from game import TILE, Game, clamp
from levels import LEVELS

WIDTH = 800
HEIGHT = 600
SCORE_BAR_HEIGHT = 50
FPS = 60  # how often we draw
SECONDS_PER_STEP = 1 / 120
MAX_FRAME_TIME = 0.1  # seconds
RESTART_DELAY = 0.5  # seconds, so a late jump doesn't skip the winning screen
CAMERA_SPEED = 8  # higher follows more tightly

SKY = (22, 28, 40)
SCORE_BAR = (34, 42, 58)
ROCK = (62, 74, 94)
ROCK_TOP = (104, 122, 146)
WATER = (50, 110, 160)
SPARK = (255, 215, 110)
WISP = (170, 220, 240)
WISP_CORE = (225, 245, 250)
EMBER = (235, 110, 50)
EMBER_CORE = (255, 180, 80)
EYES = (50, 24, 20)
HEARTH = (120, 78, 66)
HEARTH_FIRE = (250, 150, 60)
TEXT = (235, 235, 235)
OVERLAY = (0, 0, 0, 160)  # the fourth number is how solid it is, up to 255

JUMP_KEYS = (pygame.K_SPACE, pygame.K_UP, pygame.K_w)

ALL_SPARKS = sum(row.count("*") for level in LEVELS for row in level)


class State(Enum):
    START = auto()
    PLAYING = auto()
    PAUSED = auto()
    WON = auto()


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, SCORE_BAR_HEIGHT + HEIGHT))
    pygame.display.set_caption("Emberfoot")
    clock = pygame.time.Clock()
    big_font = pygame.font.Font(None, 72)
    small_font = pygame.font.Font(None, 32)
    view = screen.subsurface((0, SCORE_BAR_HEIGHT, WIDTH, HEIGHT))

    game = Game()
    camera = camera_target(game)
    state = State.START
    unused_time = 0.0
    time_since_win = 0.0
    running = True

    while running:
        # The cap stops everything leaping ahead if the window freezes for a moment.
        frame_time = min(clock.tick(FPS) / 1000, MAX_FRAME_TIME)

        # 1. Input
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                can_start = state == State.START or (
                    state == State.WON and time_since_win >= RESTART_DELAY
                )
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_SPACE and can_start:
                    game = Game()
                    camera = camera_target(game)
                    unused_time = 0.0
                    state = State.PLAYING
                elif event.key == pygame.K_p and state == State.PLAYING:
                    state = State.PAUSED
                elif event.key == pygame.K_p and state == State.PAUSED:
                    state = State.PLAYING
                elif event.key in JUMP_KEYS and state == State.PLAYING:
                    game.press_jump()

        # 2. Update: save up time, and use it in equal steps.
        if state == State.PLAYING:
            keys = pygame.key.get_pressed()
            holding_jump = any(keys[key] for key in JUMP_KEYS)
            level_before = game.level_index
            unused_time += frame_time
            while unused_time >= SECONDS_PER_STEP:
                unused_time -= SECONDS_PER_STEP
                game.step(SECONDS_PER_STEP, held_direction(keys), holding_jump)
            if game.level_index == level_before:
                camera = follow(camera, camera_target(game), frame_time)
            else:
                camera = camera_target(game)  # cut straight to the new level
            if game.won:
                time_since_win = 0.0
                state = State.WON
        elif state == State.WON:
            time_since_win += frame_time

        # 3. Draw
        draw_score_bar(screen, small_font, game)
        draw_world(view, game, camera)
        if state == State.START:
            draw_message(view, big_font, small_font, "Emberfoot", "Press Space to start")
        elif state == State.PAUSED:
            draw_message(view, big_font, small_font, "Paused", "Press P to carry on")
        elif state == State.WON:
            draw_message(view, big_font, small_font, "Home and warm!", "Press Space to play again")
        pygame.display.flip()

    pygame.quit()


def held_direction(keys):
    """Return -1 (left), 1 (right), or 0 for neither or both."""
    left = keys[pygame.K_LEFT] or keys[pygame.K_a]
    right = keys[pygame.K_RIGHT] or keys[pygame.K_d]
    return int(right) - int(left)


def camera_target(game):
    """The top left of the view that centers the player without showing past the edges."""
    x = game.player.x + game.player.width / 2 - WIDTH / 2
    y = game.player.y + game.player.height / 2 - HEIGHT / 2
    return clamp(x, 0, game.width - WIDTH), clamp(y, 0, game.height - HEIGHT)


def follow(camera, target, seconds):
    """Close part of the gap each frame, so the camera glides instead of jerking."""
    part = min(1, CAMERA_SPEED * seconds)
    return tuple(now + (goal - now) * part for now, goal in zip(camera, target))


def draw_score_bar(screen, font, game):
    pygame.draw.rect(screen, SCORE_BAR, (0, 0, WIDTH, SCORE_BAR_HEIGHT))
    labels = (
        f"Level {game.level_index + 1}",
        f"Sparks: {game.sparks_found}/{ALL_SPARKS}",
        f"Falls: {game.falls}",
        f"Time: {int(game.time)}",
    )
    for i, label in enumerate(labels):
        center_x = round((i + 0.5) * WIDTH / len(labels))
        draw_text(screen, font, label, (center_x, SCORE_BAR_HEIGHT // 2))


def draw_world(view, game, camera):
    view.fill(SKY)
    for column, row in game.solid:
        rect = pygame.Rect(column * TILE, row * TILE, TILE, TILE)
        draw_rect(view, ROCK, rect, camera)
        if (column, row - 1) not in game.solid:
            draw_rect(view, ROCK_TOP, (rect.x, rect.y, TILE, 6), camera)
    for box in game.water:
        draw_box(view, WATER, box, camera)
    for box in game.sparks:
        draw_box(view, SPARK, box, camera)
    draw_hearth(view, game.hearth, camera)
    for wisp in game.wisps:
        draw_box(view, WISP, wisp, camera)
        draw_rect(view, WISP_CORE, (wisp.x + 8, wisp.y + 8, 12, 12), camera)
    draw_player(view, game, camera)


def draw_hearth(view, box, camera):
    draw_box(view, HEARTH, box, camera)
    draw_rect(view, SKY, (box.x + 7, box.y + 10, 26, 30), camera)
    draw_rect(view, HEARTH_FIRE, (box.x + 13, box.y + 22, 14, 18), camera)


def draw_player(view, game, camera):
    player = game.player
    draw_box(view, EMBER, player, camera)
    draw_rect(view, EMBER_CORE, (player.x + 6, player.y + 14, 16, 12), camera)
    look = 3 * game.facing  # the eyes shift toward where it is heading
    draw_rect(view, EYES, (player.x + 7 + look, player.y + 6, 4, 6), camera)
    draw_rect(view, EYES, (player.x + 17 + look, player.y + 6, 4, 6), camera)


def draw_box(view, color, box, camera):
    draw_rect(view, color, (box.x, box.y, box.width, box.height), camera)


def draw_rect(view, color, rect, camera):
    """Draw something at its place in the world, as seen from the camera."""
    x, y, width, height = rect
    screen_rect = (round(x) - round(camera[0]), round(y) - round(camera[1]), width, height)
    pygame.draw.rect(view, color, screen_rect)


def draw_text(surface, font, text, center):
    image = font.render(text, True, TEXT)
    surface.blit(image, image.get_rect(center=center))


def draw_message(view, big_font, small_font, title, hint):
    """Dim the view and write a title with a smaller hint under it."""
    overlay = pygame.Surface(view.get_size(), pygame.SRCALPHA)
    overlay.fill(OVERLAY)
    view.blit(overlay, (0, 0))
    draw_text(view, big_font, title, (WIDTH // 2, HEIGHT // 3 - 30))
    draw_text(view, small_font, hint, (WIDTH // 2, HEIGHT // 3 + 30))


if __name__ == "__main__":
    main()
