"""Check that two benchmark runs of the same model gave identical answers (reproducibility).

  python scripts/compare_runs.py granite-4.1-3b granite-4.1-3b-rerun
"""
import json
import sys

import yaml

from secslm.bench.benchset import bench_dir
from secslm.bench.models import MODELS_FILE


def load(name: str) -> dict:
    cfg = yaml.safe_load(open(MODELS_FILE, encoding="utf-8"))["benchmark"]
    path = bench_dir() / cfg["set_name"] / f"{name}.jsonl"
    return {r["id"]: r for r in (json.loads(l) for l in open(path, encoding="utf-8"))}


def main() -> None:
    a, b = load(sys.argv[1]), load(sys.argv[2])
    common = sorted(set(a) & set(b))
    same = sum(a[i]["text"] == b[i]["text"] for i in common)
    secs_a = sum(a[i]["seconds"] for i in common)
    secs_b = sum(b[i]["seconds"] for i in common)
    print(f"samples compared: {len(common)}")
    print(f"identical answers: {same} ({100 * same / len(common):.1f}%)")
    print(f"total seconds: {secs_a:.0f} vs {secs_b:.0f}")
    for i in [i for i in common if a[i]["text"] != b[i]["text"]][:3]:
        print(f"--- differs: {i}\n  A: {a[i]['text'][:150]!r}\n  B: {b[i]['text'][:150]!r}")


if __name__ == "__main__":
    main()
