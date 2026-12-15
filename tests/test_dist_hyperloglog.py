from dist_hyperloglog import HyperLogLog
from dist_hyperloglog.cli import main


def test_estimate_accuracy():
    sketch = HyperLogLog(precision=12)
    for i in range(10000):
        sketch.add(f"user-{i}")
    estimate = sketch.estimate()
    assert 9000 < estimate < 11000


def test_duplicates_and_merge():
    left, right = HyperLogLog(10), HyperLogLog(10)
    for i in range(500):
        left.add(f"x{i}")
        right.add(f"x{i}")
    for i in range(500, 1000):
        right.add(f"x{i}")
    left.merge(right)
    assert 900 < left.estimate() < 1100
    assert HyperLogLog(10).estimate() == 0.0


def test_serialize_roundtrip():
    sketch = HyperLogLog(8)
    for i in range(50):
        sketch.add(i)
    restored = HyperLogLog.from_bytes(sketch.to_bytes())
    assert restored.estimate() == sketch.estimate()


def test_cli(monkeypatch, capsys):
    import io

    monkeypatch.setattr("sys.stdin", io.StringIO("a\nb\na\nc\n"))
    assert main(["--json"]) == 0
    assert '"estimate"' in capsys.readouterr().out
