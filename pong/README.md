# Pong

Classic Pong against the computer, written in Python with [pygame-ce](https://pyga.me).

First to 7 points wins. The ball speeds up with every hit, and hitting it near
the end of your paddle sends it off at a steeper angle.

## Run it

From the top folder of this repo:

```
uv run pong/main.py
```

## Controls

| Key | Action |
|---|---|
| Up/Down or W/S | Move your paddle (hold) |
| Space | Start, or play again |
| P | Pause or resume |
| Esc | Quit |

## The code

- `game.py`: the rules. It doesn't use pygame, so it can be tested without a window.
- `main.py`: the window, drawing, keyboard and game loop.

Speeds, sizes and the winning score are constants at the top of `game.py`. To
change the difficulty, change `COMPUTER_SPEED`.

Run the tests with `uv run pytest pong`.
