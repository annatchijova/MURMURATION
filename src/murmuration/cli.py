from __future__ import annotations

import argparse
import json
import sys
import time

from .model import Flock, Frame
from .render import render


def _parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="murmuration",
        description="Watch a small flock organize itself in a terminal.",
    )
    p.add_argument("--seed", type=int, default=1, help="initial flock seed (default: 1)")
    p.add_argument("--birds", type=int, default=24, help="number of birds (default: 24)")
    p.add_argument("--width", type=int, default=60, help="world width (default: 60)")
    p.add_argument("--height", type=int, default=22, help="world height (default: 22)")
    p.add_argument("--steps", type=int, default=120, help="steps to render (default: 120)")
    p.add_argument("--delay", type=float, default=0.08, help="seconds between frames (default: 0.08)")
    p.add_argument("--ascii", action="store_true", help="use ASCII instead of arrow glyphs")
    p.add_argument("--no-clear", action="store_true", help="print frames sequentially instead of clearing")
    p.add_argument("--json", action="store_true", help="emit JSON Lines instead of animation")
    return p


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    if args.steps < 0:
        raise SystemExit("--steps must be non-negative")
    if args.delay < 0:
        raise SystemExit("--delay must be non-negative")

    flock = Flock.seeded(
        width=args.width,
        height=args.height,
        count=args.birds,
        seed=args.seed,
    )

    frames = flock.run(args.steps)
    if args.json:
        for frame in frames:
            print(json.dumps(_frame_dict(frame), sort_keys=True, separators=(",", ":")))
        return 0

    for i, frame in enumerate(frames):
        if not args.no_clear:
            sys.stdout.write("\x1b[2J\x1b[H")
        sys.stdout.write(render(frame, ascii_only=args.ascii))
        sys.stdout.write(f"\nstep={frame.step} seed={args.seed} birds={len(frame.birds)}\n")
        sys.stdout.flush()
        if i != args.steps and args.delay:
            time.sleep(args.delay)
    return 0


def _frame_dict(frame: Frame) -> dict[str, object]:
    return {
        "step": frame.step,
        "width": frame.width,
        "height": frame.height,
        "birds": [
            {"x": b.x, "y": b.y, "vx": b.vx, "vy": b.vy}
            for b in frame.birds
        ],
    }


if __name__ == "__main__":
    raise SystemExit(main())
