from __future__ import annotations

MASK64 = (1 << 64) - 1


class SplitMix64:
    """Tiny specified PRNG used only to create an initial flock.

    SplitMix64 is compact, fast, and easy to reproduce in other languages.
    MURMURATION does not need cryptographic randomness; it needs a seed to
    describe the same initial sky everywhere.
    """

    __slots__ = ("_state",)

    def __init__(self, seed: int):
        self._state = seed & MASK64

    def next_u64(self) -> int:
        self._state = (self._state + 0x9E3779B97F4A7C15) & MASK64
        z = self._state
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK64
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK64
        return (z ^ (z >> 31)) & MASK64

    def randbelow(self, n: int) -> int:
        if n <= 0:
            raise ValueError("n must be positive")
        # Rejection sampling avoids modulo bias and specifies the mapping from
        # the 64-bit generator to a bounded integer.
        limit = (1 << 64) - ((1 << 64) % n)
        while True:
            value = self.next_u64()
            if value < limit:
                return value % n

    def shuffle(self, values: list[int]) -> None:
        for i in range(len(values) - 1, 0, -1):
            j = self.randbelow(i + 1)
            values[i], values[j] = values[j], values[i]
