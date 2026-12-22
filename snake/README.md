# Snake

Classic Snake, written in Python with [pygame-ce](https://pyga.me).

Eat the food to grow and speed up. Hitting a wall or yourself ends the game.

## Run it

From the top folder of this repo:

```
uv run snake/main.py
```

## Controls

| Key | Action |
|---|---|
| Arrows or WASD | Steer |
| Space | Start, or play again |
| P | Pause or resume |
| Esc | Quit |

## The code

- `game.py`: the rules. It doesn't use pygame, so it can be tested without a window.
- `main.py`: the window, drawing, keyboard and game loop.
- `best_score.py`: loads and saves the best score, in `best_score.txt`. Delete that file to reset it.

Board size and speed are constants at the top of `game.py`. Colors are at the top of `main.py`.

Run the tests with `uv run pytest snake`.
