"""Exercise the documented CLI with a real fixture and targeted edge cases."""

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent


def invoke(path):
    return subprocess.run([sys.executable, "-X", "utf8", "app.py", str(path), "--json"], cwd=ROOT,
                          text=True, capture_output=True, encoding="utf-8", timeout=15)


def rejects(payload):
    with TemporaryDirectory() as temporary:
        path = Path(temporary) / "bad.json"
        path.write_text(json.dumps(payload), encoding="utf-8")
        result = invoke(path)
        assert result.returncode == 2 and "error:" in result.stderr.lower(), result


sample = invoke("sample.json")
assert sample.returncode == 0, sample.stderr
report = json.loads(sample.stdout)
rejects([])

from core import shares
from itertools import product

assert [item["delivered"] for desk in report["desks"] for item in desk["supplies"]] == [4, 1, 4, 4, 0, 3, 0, 3]
assert report["balances"]["pen"] == {"stock": 8, "delivered": 8, "left": 0, "unmet": 3}
assert report["balances"]["notebook"]["left"] == 2 and report["balances"]["eraser"]["unmet"] == 1
for requests in product(range(4), repeat=3):
    for stock in range(10):
        remaining, expected = stock, [0, 0, 0]
        for _ in range(max(requests)):
            for pos, need in enumerate(requests):
                if expected[pos] < need and remaining:
                    expected[pos] += 1
                    remaining -= 1
        assert shares(requests, stock) == expected
assert shares([1000000000, 1000000000], 1000000000) == [500000000, 500000000]
rejects({"stock": {"pen": True}, "desks": [{"desk": "One", "priority": 1, "needs": {"pen": 1}}]})
rejects({"stock": {}, "desks": [{"desk": "One", "priority": 0, "needs": {}}]})

print("Synthetic sample and edge cases passed.")

root = Path(__file__).resolve().parent
with TemporaryDirectory() as directory:
    path = Path(directory) / "case.json"
    data = json.loads((root / "sample.json").read_text(encoding="utf-8"))
    data.update({'stock': {'pen': 1}, 'desks': [{'desk': 'A', 'priority': 1, 'needs': {'pen': 2, 'book': 1}}]})
    path.write_text(json.dumps(data), encoding="utf-8-sig")
    args = [sys.executable, "app.py"] + [str(path)]
    text = subprocess.check_output(args, cwd=root, timeout=30)
    assert b"Restock:" in text
    args.append("--json")
    actual = json.loads(subprocess.check_output(args, cwd=root, timeout=30))
    assert actual["restock"] == {'pen': 1, 'book': 1}, actual

    data.update({'stock': {'pen': -1}})
    path.write_text(json.dumps(data), encoding="utf-8")
    bad = subprocess.run(args, cwd=root, capture_output=True, timeout=30)
    assert bad.returncode == 2 and bad.stderr and not bad.stdout, bad
print("restock and input validation passed.")
