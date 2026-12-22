# Tumbleglass

Pieces of colored glass fall into the window. When a piece lands, it breaks
into loose tiles that tumble down. Connect five or more tiles of one color, side
by side or up and down, to shatter them.

Tiles left hanging fall into the gap, and if that makes another group, it's a
chain worth more points. Pieces fall faster as you shatter more glass. The game
ends when there's no room for the next piece.

## Run it

From the top folder of this repo:

```
uv run tumbleglass/main.py
```

## Controls

| Key | Action |
|---|---|
| Left/Right or A/D | Move |
| Up or W | Turn |
| Down or S | Fall faster (hold) |
| Space | Drop, start, or play again |
| P | Pause or resume |
| Esc | Quit |

## The code

- `game.py`: the rules. It doesn't use pygame, so it can be tested without a window.
- `main.py`: the window, drawing, keyboard and game loop.
- `best_score.py`: loads and saves the best score, in `best_score.txt`. Delete that file to reset it.

Shapes, speeds and the group size are constants at the top of `game.py`.

Run the tests with `uv run pytest tumbleglass`.
