# Minigames

Small classic games, written in Python with [pygame-ce](https://pyga.me) to
learn game development one concept at a time.

| Game | What it introduces |
|---|---|
| [Snake](snake/) | Game loop, fixed timestep, game states, grid collisions, saving a score |
| [Pong](pong/) | Velocity, angles, box collisions, held keys, a computer opponent |
| [Breakout](breakout/) | Many objects at once, bouncing off the right side, levels as data, lives |
| [Flappy Bird](flappy_bird/) | Gravity, a scrolling world, creating and removing obstacles, depth |
| [Moth Swarm](moth_swarm/) | Shooting, enemies that move as a group, sprites and animation |
| [Tumbleglass](tumbleglass/) | Rotating shapes on a grid, finding connected tiles, chain reactions |
| [Emberfoot](emberfoot/) | Running and jumping that feel good, tile maps, a camera that follows you |

## Play

You need [uv](https://docs.astral.sh/uv/), which installs everything else the first time.

```
uv run snake/main.py
uv run pong/main.py
uv run breakout/main.py
uv run flappy_bird/main.py
uv run moth_swarm/main.py
uv run tumbleglass/main.py
uv run emberfoot/main.py
```

## Test

Run one game's tests at a time. Each game is self-contained, so they use the
same file names and can't be tested together.

```
uv run pytest snake
uv run pytest pong
uv run pytest breakout
uv run pytest flappy_bird
uv run pytest moth_swarm
uv run pytest tumbleglass
uv run pytest emberfoot
```
