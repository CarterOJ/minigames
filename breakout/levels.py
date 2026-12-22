"""The brick layouts, drawn as text so they are easy to read and change.

Each character is one brick: a number is how many hits it takes, and a dot is a
gap. Every row must be COLUMNS characters wide.
"""

COLUMNS = 10

LEVELS = [
    [
        "1111111111",
        "1111111111",
        "1111111111",
        "1111111111",
    ],
    [
        "2222222222",
        "1.1.1.1.1.",
        ".1.1.1.1.1",
        "1.1.1.1.1.",
        ".1.1.1.1.1",
    ],
    [
        "..1....1..",
        "...1111...",
        "..122221..",
        ".11.11.11.",
        "1111111111",
        "1.111111.1",
        "1.1....1.1",
    ],
]
