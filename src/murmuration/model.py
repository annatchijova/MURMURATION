from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Iterator

from .prng import SplitMix64


@dataclass(frozen=True, slots=True)
class Bird:
    """One bird on a toroidal integer grid."""

    x: int
    y: int
    vx: int
    vy: int


@dataclass(frozen=True, slots=True)
class Frame:
    width: int
    height: int
    birds: tuple[Bird, ...]
    step: int


class Flock:
    """A small integer-grid flock.

    The rules are intentionally discrete. There are no floating-point vectors,
    no hidden wall-clock inputs, and no dependence on terminal size. A seeded
    run is therefore reproducible across ordinary Python installations.
    """

    _DIRECTIONS = (
        (-1, -1), (0, -1), (1, -1),
        (-1, 0),            (1, 0),
        (-1, 1),  (0, 1),   (1, 1),
    )

    def __init__(self, width: int, height: int, birds: Iterable[Bird]):
        if width < 5 or height < 5:
            raise ValueError("width and height must both be at least 5")
        normalized = []
        for bird in birds:
            if (bird.vx, bird.vy) not in self._DIRECTIONS:
                raise ValueError("bird velocity must be one of the 8 unit directions")
            normalized.append(
                Bird(bird.x % width, bird.y % height, bird.vx, bird.vy)
            )
        if not normalized:
            raise ValueError("a flock needs at least one bird")
        self.width = width
        self.height = height
        self._birds = tuple(normalized)
        self._step = 0

    @classmethod
    def seeded(
        cls,
        *,
        width: int = 60,
        height: int = 22,
        count: int = 24,
        seed: int = 1,
    ) -> "Flock":
        if count < 1:
            raise ValueError("count must be positive")
        if count > width * height:
            raise ValueError("count cannot exceed the number of cells")
        rng = SplitMix64(seed)
        cells = list(range(width * height))
        rng.shuffle(cells)
        cells = cells[:count]
        birds = []
        for cell in cells:
            x = cell % width
            y = cell // width
            vx, vy = cls._DIRECTIONS[rng.randbelow(len(cls._DIRECTIONS))]
            birds.append(Bird(x, y, vx, vy))
        return cls(width, height, birds)

    @property
    def birds(self) -> tuple[Bird, ...]:
        return self._birds

    @property
    def step_number(self) -> int:
        return self._step

    def frame(self) -> Frame:
        return Frame(self.width, self.height, self._birds, self._step)

    def step(self) -> Frame:
        """Advance one tick using separation, alignment, and weak cohesion.

        Neighborhoods use wrapped Chebyshev distance. Each rule casts a vote
        for one of the eight discrete directions. Separation has priority;
        otherwise alignment wins ties over cohesion, then current velocity.
        """
        snapshot = self._birds
        next_birds = tuple(self._advance_one(i, snapshot) for i in range(len(snapshot)))
        self._birds = next_birds
        self._step += 1
        return self.frame()

    def run(self, steps: int) -> Iterator[Frame]:
        if steps < 0:
            raise ValueError("steps cannot be negative")
        yield self.frame()
        for _ in range(steps):
            yield self.step()

    def _advance_one(self, index: int, birds: tuple[Bird, ...]) -> Bird:
        bird = birds[index]
        near = []
        very_near = []
        for j, other in enumerate(birds):
            if j == index:
                continue
            dx = self._wrapped_delta(bird.x, other.x, self.width)
            dy = self._wrapped_delta(bird.y, other.y, self.height)
            distance = max(abs(dx), abs(dy))
            if distance <= 4:
                near.append((other, dx, dy))
            if distance <= 1:
                very_near.append((other, dx, dy))

        if very_near:
            # Move away from crowding. Sum inverse displacement signs rather
            # than magnitudes so a single bird cannot dominate by distance.
            sx = -sum(_sign(dx) for _, dx, _ in very_near)
            sy = -sum(_sign(dy) for _, _, dy in very_near)
            vx, vy = _direction(sx, sy, fallback=(bird.vx, bird.vy))
        elif near:
            align_x = sum(other.vx for other, _, _ in near)
            align_y = sum(other.vy for other, _, _ in near)
            cohesion_x = sum(dx for _, dx, _ in near)
            cohesion_y = sum(dy for _, _, dy in near)

            alignment = _direction(align_x, align_y, fallback=(bird.vx, bird.vy))
            cohesion = _direction(cohesion_x, cohesion_y, fallback=(bird.vx, bird.vy))

            # Alignment is the flocking backbone. Cohesion nudges only when
            # it agrees on at least one axis or alignment would reverse both.
            if _supports(alignment, cohesion):
                vx, vy = _merge(alignment, cohesion)
            else:
                vx, vy = alignment
        else:
            vx, vy = bird.vx, bird.vy

        return Bird(
            (bird.x + vx) % self.width,
            (bird.y + vy) % self.height,
            vx,
            vy,
        )

    @staticmethod
    def _wrapped_delta(origin: int, target: int, size: int) -> int:
        raw = target - origin
        half = size // 2
        if raw > half:
            return raw - size
        if raw < -half:
            return raw + size
        return raw


def _sign(value: int) -> int:
    return (value > 0) - (value < 0)


def _direction(x: int, y: int, *, fallback: tuple[int, int]) -> tuple[int, int]:
    sx, sy = _sign(x), _sign(y)
    if sx == 0 and sy == 0:
        return fallback
    return sx, sy


def _supports(a: tuple[int, int], b: tuple[int, int]) -> bool:
    ax, ay = a
    bx, by = b
    return (ax == bx and ax != 0) or (ay == by and ay != 0) or (ax == -bx and ay == -by)


def _merge(a: tuple[int, int], b: tuple[int, int]) -> tuple[int, int]:
    x = a[0] if a[0] == b[0] else (a[0] or b[0])
    y = a[1] if a[1] == b[1] else (a[1] or b[1])
    if x == 0 and y == 0:
        return a
    return _sign(x), _sign(y)
