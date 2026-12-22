# Breakout

Break all the bricks to clear a level. There are three levels, and you have
three lives. Bricks with a white outline take two hits.

Hitting the ball near the end of your paddle sends it off at a wider angle.

## Run it

From the top folder of this repo:

```
uv run breakout/main.py
```

## Controls

| Key | Action |
|---|---|
| Left/Right or A/D | Move your paddle (hold) |
| Space | Start, launch the ball, or play again |
| P | Pause or resume |
| Esc | Quit |

## The code

- `game.py`: the rules. It doesn't use pygame, so it can be tested without a window.
- `levels.py`: the brick layouts, drawn as text. Add your own to `LEVELS`.
- `main.py`: the window, drawing, keyboard and game loop.

Speeds, sizes and lives are constants at the top of `game.py`.

Run the tests with `uv run pytest breakout`.
