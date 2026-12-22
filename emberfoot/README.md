# Emberfoot

You are a small ember far from home. Run and jump through three cold caves to
reach the hearth at the end of each one.

Water and wisps send you back to the start of the cave, but you can try as many
times as you like. Sparks are optional: see if you can find them all.

## Run it

From the top folder of this repo:

```
uv run emberfoot/main.py
```

## Controls

| Key | Action |
|---|---|
| Left/Right or A/D | Run |
| Space, Up or W | Jump (hold to go higher) |
| P | Pause or resume |
| Esc | Quit |

Space also starts the game.

## The code

- `game.py`: the rules. It doesn't use pygame, so it can be tested without a window.
- `levels.py`: the caves, drawn as text. Add your own to `LEVELS`, at least 20 tiles wide and 15 tall.
- `main.py`: the window, drawing, camera, keyboard and game loop.

Running, jumping and gravity are constants at the top of `game.py`.

Run the tests with `uv run pytest emberfoot`.
