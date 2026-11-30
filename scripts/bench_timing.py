"""Where did the benchmark time go? Seconds per sample by prompt length and output length.

  python scripts/bench_timing.py --model granite-4.1-3b
"""
import argparse
import json
from collections import defaultdict

import yaml

from secslm.bench.benchset import bench_dir
from secslm.bench.models import MODELS_FILE

BUCKETS = [0, 500, 1000, 1500, 2000, 2500, 10**9]


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--model", required=True)
    args = p.parse_args()
    cfg = yaml.safe_load(open(MODELS_FILE, encoding="utf-8"))["benchmark"]
    rows = [json.loads(l) for l in open(bench_dir() / cfg["set_name"] / f"{args.model}.jsonl", encoding="utf-8")]

    by_bucket = defaultdict(list)
    for r in rows:
        if not r["text"]:
            continue
        for lo, hi in zip(BUCKETS, BUCKETS[1:]):
            if lo <= r["input_tokens"] < hi:
                by_bucket[(lo, hi)].append(r)

    print(f"{'input tokens':>14} | {'n':>4} | {'s/sample':>8} | {'mean out tok':>12} | {'hit 512 cap':>11}")
    for (lo, hi), rs in sorted(by_bucket.items()):
        sec = sum(r["seconds"] for r in rs) / len(rs)
        out = sum(r["output_tokens"] for r in rs) / len(rs)
        capped = sum(r["output_tokens"] >= 512 for r in rs)
        label = f"{lo}-{hi if hi < 10**9 else '...'}"
        print(f"{label:>14} | {len(rs):>4} | {sec:>8.2f} | {out:>12.0f} | {capped:>11}")


if __name__ == "__main__":
    main()
