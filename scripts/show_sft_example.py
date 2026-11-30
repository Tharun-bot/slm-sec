"""Print one SFT record exactly as the model will see it.

  python scripts/show_sft_example.py                      # first vulnerable train record
  python scripts/show_sft_example.py --split test --label 0 --source bigvul
"""
import argparse
import json

from secslm.common.config import get_path
from secslm.data.quality import load_dataset_config


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--split", default="train")
    p.add_argument("--label", type=int, default=1)
    p.add_argument("--source")
    args = p.parse_args()

    version = load_dataset_config()["sft"]["output_version"]
    path = get_path("data_dir") / "sft" / version / f"{args.split}.jsonl"
    with open(path, encoding="utf-8") as f:
        for line in f:
            rec = json.loads(line)
            if rec["meta"]["label"] != args.label or (args.source and rec["meta"]["source"] != args.source):
                continue
            print(f"id: {rec['id']}  meta: {rec['meta']}\n")
            for m in rec["messages"]:
                print(f"----- {m['role'].upper()} -----")
                print(m["content"])
            return
    print("no matching record")


if __name__ == "__main__":
    main()
