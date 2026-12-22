# Flappy Bird

Flap to stay in the air and fly through the gaps. Each pair of pipes is worth
one point. Hitting a pipe or the ground ends the game.

## Run it

From the top folder of this repo:

```
uv run flappy_bird/main.py
```

## Controls

| Key | Action |
|---|---|
| Space, Up or W | Flap, start, or try again |
| P | Pause or resume |
| Esc | Quit |

## The code

- `game.py`: the rules. It doesn't use pygame, so it can be tested without a window.
- `main.py`: the window, drawing, keyboard and game loop.
- `best_score.py`: loads and saves the best score, in `best_score.txt`. Delete that file to reset it.

Gravity, speeds and pipe sizes are constants at the top of `game.py`. To change
the difficulty, change `PIPE_GAP`.

Run the tests with `uv run pytest flappy_bird`.
