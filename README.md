# Minigames

Small classic games, written in Python with [pygame-ce](https://pyga.me) to
learn game development one concept at a time.

| Game | What it introduces |
|---|---|
| [Snake](snake/) | Game loop, fixed timestep, game states, grid collisions, saving a score |
| [Pong](pong/) | Velocity, angles, box collisions, held keys, a computer opponent |

## Play

You need [uv](https://docs.astral.sh/uv/), which installs everything else the first time.

```
uv run snake/main.py
uv run pong/main.py
```

## Test

Run one game's tests at a time. Each game is self-contained, so they use the
same file names and can't be tested together.

```
uv run pytest snake
uv run pytest pong
```
