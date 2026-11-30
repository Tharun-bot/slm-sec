"""Run one model on a handful of validation samples and show raw output + parse result.

  python scripts/smoke_test_model.py --model qwen2.5-coder-1.5b --n 3
"""
import argparse
import json

from secslm.bench.models import get_model
from secslm.bench.parse import parse_output
from secslm.bench.runner import ModelRunner
from secslm.common.config import get_path
from secslm.data.quality import load_dataset_config


def pick_samples(n: int, source: str | None) -> list[dict]:
    version = load_dataset_config()["sft"]["output_version"]
    path = get_path("data_dir") / "sft" / version / "val.jsonl"
    want = {0: n, 1: n}
    picked = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            rec = json.loads(line)
            label = rec["meta"]["label"]
            if source and rec["meta"]["source"] != source:
                continue
            if want[label] > 0 and len(rec["messages"][1]["content"]) < 3000:
                picked.append(rec)
                want[label] -= 1
            if not any(want.values()):
                break
    return picked


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--model", required=True)
    p.add_argument("--n", type=int, default=3, help="samples per label")
    p.add_argument("--model-path", help="load from a local folder instead of Hugging Face")
    p.add_argument("--source", help="only samples from this dataset, e.g. juliet_java")
    args = p.parse_args()

    spec = get_model(args.model)
    runner = ModelRunner(spec, model_path=args.model_path)
    samples = pick_samples(args.n, args.source)

    for rec in samples:
        prompt = rec["messages"][:2]               # system + user, never the expected answer
        [result], seconds = runner.generate([prompt], spec["max_new_tokens"])
        parsed = parse_output(result["text"])
        print("=" * 80)
        print(f"{rec['id']} | gold label={rec['meta']['label']} cwe={rec['meta']['cwe']} "
              f"lines={rec['meta']['flaw_lines']}")
        print(f"tokens in={result['input_tokens']} out={result['output_tokens']} | {seconds:.1f}s")
        print("--- raw output ---")
        print(result["text"][:1500])
        print(f"--- parse: {parsed['status']} | vulnerable={parsed['vulnerable']} | {parsed['reason'] or ''}")


if __name__ == "__main__":
    main()
