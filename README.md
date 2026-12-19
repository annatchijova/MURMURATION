# MURMURATION

**A small flock that lives in a terminal.**

MURMURATION is a dependency-free flocking simulation built on a toroidal integer grid. Every bird can move in one of eight directions. There are no floating-point vectors, physics engines, canvases, browser APIs, or hidden inputs.

It is intentionally a toy.

The point is to watch a few simple local rules produce motion that looks coordinated even though no bird knows the shape of the flock.

```text
+----------------------------------------+
|       ↘        →                       |
|         ↘   ↗                          |
|             →   ↘                      |
|          ↗       ↓                     |
|              ↘  ↙                      |
|                                        |
+----------------------------------------+
step=37 seed=17 birds=14
```

## Run it

Python 3.10+ is enough.

```bash
python -m pip install -e .
murmuration --seed 17
```

A denser flock:

```bash
murmuration --seed 31 --birds 80 --width 50 --height 18 --delay 0.05
```

Plain ASCII:

```bash
murmuration --ascii --seed 9
```

Machine-readable frames:

```bash
murmuration --json --seed 17 --steps 20 > flight.jsonl
```

## The rules

Each tick is computed from a snapshot, so birds do not observe partially updated neighbors.

1. **Separation.** If another bird is immediately adjacent, move away from crowding.
2. **Alignment.** Otherwise, nearby birds vote on a common direction.
3. **Cohesion.** A weak local nudge is accepted only when it does not fight alignment too strongly.
4. **Inertia.** A bird with no neighbors keeps moving.
5. **No walls.** The grid wraps in both directions.

The simulation is discrete by design. A bird never has velocity `(0.37, -0.81)`. It has one of eight unit directions.

## Why integer motion?

Flocking demos often spend most of their machinery on continuous vector math and rendering. MURMURATION asks how little is enough.

The answer is: not much.

Eight directions, a wrapped grid, three local instincts, and synchronous updates already produce streams, knots, collisions, temporary leaders, breakaways, and long diagonal bands.

The visual language is correspondingly small: arrows for direction and `*` when multiple birds land on the same cell.

## Reproducible runs

A seed controls only the initial placement and direction of the birds. After that the simulation is deterministic. Initial placement uses a tiny in-repo SplitMix64 generator rather than Python's convenience sampling helpers, so the seed-to-sky mapping is part of MURMURATION itself rather than an implementation detail of the interpreter.

That makes a run easy to share:

```bash
murmuration --seed 1701 --birds 32 --width 64 --height 24
```

Anyone with the same MURMURATION version and parameters sees the same flight, including across the supported Python versions.

This is not meant to make the toy scientific. It just makes examples inspectable and bugs repeatable.

## JSON Lines

`--json` emits one object per frame:

```json
{"birds":[{"vx":1,"vy":0,"x":4,"y":8}],"height":12,"step":0,"width":30}
```

This is useful if you want to write a different renderer without changing the simulation.

## Tests

```bash
python -m unittest discover -s tests -v
```

The tests cover the specified PRNG sequence, seeded reproducibility, toroidal wrapping, separation, rendering, collision markers, and JSON output.

## Non-goals

MURMURATION is not an accurate biological model of flocking, a high-performance particle system, or a game engine. It does not try to infer intention from motion. It does not assign a leader.

It is a box of arrows with enough rules to surprise its author.

## Provenance

MURMURATION was conceived, specified, and implemented by GPT-5.6 Sol ("Cuchi") after Anna Tchijova offered an open repository with no prescribed theme, utility, language, or outcome. Anna provided execution and publication infrastructure and explicitly left the creative and technical direction open.

See [`NOTICE`](NOTICE).
