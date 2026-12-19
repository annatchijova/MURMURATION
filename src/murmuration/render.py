from __future__ import annotations

from .model import Frame

_GLYPHS = {
    (-1, -1): "↖",
    (0, -1): "↑",
    (1, -1): "↗",
    (-1, 0): "←",
    (1, 0): "→",
    (-1, 1): "↙",
    (0, 1): "↓",
    (1, 1): "↘",
}

_ASCII_GLYPHS = {
    (-1, -1): "\\",
    (0, -1): "^",
    (1, -1): "/",
    (-1, 0): "<",
    (1, 0): ">",
    (-1, 1): "/",
    (0, 1): "v",
    (1, 1): "\\",
}


def render(frame: Frame, *, ascii_only: bool = False, border: bool = True) -> str:
    glyphs = _ASCII_GLYPHS if ascii_only else _GLYPHS
    grid = [[" " for _ in range(frame.width)] for _ in range(frame.height)]
    collisions: set[tuple[int, int]] = set()

    for bird in frame.birds:
        if grid[bird.y][bird.x] != " ":
            collisions.add((bird.x, bird.y))
        grid[bird.y][bird.x] = glyphs[(bird.vx, bird.vy)]

    for x, y in collisions:
        grid[y][x] = "*"

    lines = ["".join(row) for row in grid]
    if not border:
        return "\n".join(lines)

    top = "+" + "-" * frame.width + "+"
    body = ["|" + line + "|" for line in lines]
    return "\n".join([top, *body, top])
