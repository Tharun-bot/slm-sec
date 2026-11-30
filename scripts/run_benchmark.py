"""Run one model on the fixed benchmark set and save every prediction.

  python scripts/run_benchmark.py --model granite-4.1-3b
  python scripts/run_benchmark.py --model my-finetuned --model-path runs/train/.../merged   (slice 6)

Output: runs/bench/<set>/<model>.jsonl  (one line per sample; re-running resumes where it stopped)
"""
import argparse
import json
import sys
import time

import yaml

from secslm.bench.benchset import bench_dir, load_or_create_bench_set
from secslm.bench.models import MODELS_FILE, get_model
from secslm.bench.parse import parse_output
from secslm.bench.runner import ModelRunner
from secslm.common.logging_utils import get_logger

log = get_logger("run_benchmark")


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--model", required=True, help="name from config/models.yaml")
    p.add_argument("--model-path", help="local folder (fine-tuned model); --model then names the run")
    p.add_argument("--base", help="with --model-path: which models.yaml entry the settings come from")
    args = p.parse_args()

    cfg = yaml.safe_load(open(MODELS_FILE, encoding="utf-8"))["benchmark"]

    spec = dict(get_model(args.base or args.model))
    spec["name"] = args.model
    samples = load_or_create_bench_set(cfg)

    out_dir = bench_dir() / cfg["set_name"]
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{args.model}.jsonl"
    done = set()
    if out_path.exists():
        with open(out_path, encoding="utf-8") as f:
            done = {json.loads(line)["id"] for line in f}
    todo = [s for s in samples if s["id"] not in done]
    log.info("%s: %d samples in set, %d already done, %d to run", args.model, len(samples), len(done), len(todo))
    if not todo:
        return 0

    runner = ModelRunner(spec, model_path=args.model_path)

    # measure prompt length once; sorting by length means batches contain similar lengths,
    # so less time is wasted on padding
    sized = []
    with open(out_path, "a", encoding="utf-8") as out:
        for s in todo:
            n_tokens = runner.count_tokens(s["messages"][:2])
            if n_tokens > spec["max_input_tokens"]:
                out.write(json.dumps({"id": s["id"], "meta": s["meta"], "text": "", "input_tokens": n_tokens,
                                      "output_tokens": 0, "seconds": 0.0,
                                      "parsed": {"status": "invalid", "reason": "prompt too long",
                                                 "vulnerable": None, "analysis": None}}) + "\n")
                continue
            sized.append((n_tokens, s))
    sized.sort(key=lambda x: x[0])

    bs = spec["batch_size"]
    start = time.time()
    with open(out_path, "a", encoding="utf-8") as out:
        for i in range(0, len(sized), bs):
            batch = [s for _, s in sized[i:i + bs]]
            results, seconds = runner.generate([s["messages"][:2] for s in batch], spec["max_new_tokens"])
            for s, res in zip(batch, results):
                out.write(json.dumps({
                    "id": s["id"], "meta": s["meta"], "text": res["text"],
                    "input_tokens": res["input_tokens"], "output_tokens": res["output_tokens"],
                    "seconds": seconds / len(batch),   # this sample's share of the batch time
                    "parsed": parse_output(res["text"]),
                }, ensure_ascii=False) + "\n")
            out.flush()                                 # a crash loses at most one batch
            done_n = min(i + bs, len(sized))
            if done_n % (bs * 10) == 0 or done_n == len(sized):
                log.info("  %d/%d (%.0fs)", done_n, len(sized), time.time() - start)

    log.info("Wrote %s", out_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
