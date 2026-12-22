# Moth Swarm

You are a firefly guarding four lanterns. Shoot sparks at the moths before the
swarm sinks down to the lanterns, and dodge the dust they drop.

Dust dims a lantern, and three hits put it out. The game ends when you run out
of lives, every lantern is out, or the moths arrive. Each wave is faster, but
starts with all the lanterns lit again.

## Run it

From the top folder of this repo:

```
uv run moth_swarm/main.py
```

## Controls

| Key | Action |
|---|---|
| Left/Right or A/D | Move (hold) |
| Space | Shoot (hold), start, or play again |
| P | Pause or resume |
| Esc | Quit |

## The code

- `game.py`: the rules. It doesn't use pygame, so it can be tested without a window.
- `art.py`: the pictures and swarm shapes, drawn as text.
- `main.py`: the window, drawing, keyboard and game loop.
- `best_score.py`: loads and saves the best score, in `best_score.txt`. Delete that file to reset it.

Speeds, lives and timings are constants at the top of `game.py`.

Run the tests with `uv run pytest moth_swarm`.
