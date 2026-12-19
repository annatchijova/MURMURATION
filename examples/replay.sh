#!/usr/bin/env sh
set -eu

# A compact flight chosen only because its early motion is easy to see.
exec python -m murmuration --seed 1701 --birds 32 --width 64 --height 24 --steps 180 --delay 0.06 "$@"
