"""CLI for dist-hyperloglog."""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .core import HyperLogLog


def build_parser():
    p = argparse.ArgumentParser(
        prog="dist-hyperloglog", description="Estimate cardinality of stdin lines."
    )
    p.add_argument("--precision", type=int, default=10)
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    sketch = HyperLogLog(args.precision)
    count = 0
    for line in sys.stdin.read().splitlines():
        if line.strip():
            sketch.add(line.strip())
            count += 1
    result = {"lines": count, "estimate": sketch.estimate()}
    print(
        json.dumps(result, indent=2)
        if args.json
        else f"lines={count} estimate={result['estimate']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
