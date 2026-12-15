# dist-hyperloglog

Pure-Python HyperLogLog cardinality estimator with register merging and binary serialization, using linear-counting correction for small ranges. A Python package for distributed systems, queues, and resilience that runs locally, with a test suite designed to pass completely offline.

## Problem

Exact distinct counts need exact memory. HyperLogLog keeps `2^p` byte registers and estimates cardinality within a few percent — ideal for analytics sketches that must merge across shards.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Estimate distinct lines on stdin:

```bash
printf "a\nb\na\n" | dist-hyperloglog --precision 12 --json
```

3. Python API:

```bash
python3 -c "from dist_hyperloglog import HyperLogLog; h=HyperLogLog(); h.add('x'); print(h.estimate())"
```

## Architecture

Items hash via SHA-256; the top `p` bits pick a register, the remaining bit pattern gives rho (leading zeros + 1). Estimation uses the harmonic-mean formula with linear counting for small cardinalities. Merging is elementwise max.

## Usage

```python
from dist_hyperloglog import HyperLogLog

h = HyperLogLog(precision=12)
for user in users:
    h.add(user)
print(h.estimate())
```

CLI flags: `--precision` (4–16) and `--json`. Items are read line by line from stdin.

## License

Apache-2.0. See [LICENSE](LICENSE).
