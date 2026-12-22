"""The pictures and swarm shapes, drawn as text so they are easy to change.

In pictures, "#" is the main color, "o" is the glow color and a dot is empty.
In swarm shapes, "m" is a moth and a dot is a gap.
"""

FIREFLY = [
    "....#....",
    "...###...",
    ".#######.",
    "##.###.##",
    "...ooo...",
]

# Two pictures of the same moth. Swapping between them makes it flap.
MOTH_FRAMES = [
    [
        "...#.#...",
        "##..o..##",
        "####o####",
        "####o####",
        ".##.o.##.",
        "....o....",
    ],
    [
        "...#.#...",
        "....o....",
        "..##o##..",
        "..##o##..",
        "..##o##..",
        "...#o#...",
    ],
]

SWARMS = [
    [
        "m.m.mm.m.m",
        ".mmmmmmmm.",
        "..mmmmmm..",
    ],
    [
        "mm......mm",
        ".mmm..mmm.",
        "..mmmmmm..",
        "....mm....",
    ],
    [
        "...mmmm...",
        ".mmm..mmm.",
        "mm.mmmm.mm",
        ".m.m..m.m.",
    ],
]
