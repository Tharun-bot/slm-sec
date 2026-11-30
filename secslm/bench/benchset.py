"""Builds the fixed benchmark set: the same samples for every model, every time."""
import hashlib
import json
import random
from collections import defaultdict

from secslm.common.config import get_path
from secslm.data.quality import load_dataset_config


def bench_dir():
    return get_path("runs_dir") / "bench"


def build_bench_set(cfg: dict) -> tuple[list[dict], str]:
    """Stratified sample: N vulnerable + N not vulnerable per source. Returns (records, sha256)."""
    version = load_dataset_config()["sft"]["output_version"]
    path = get_path("data_dir") / "sft" / version / f"{cfg['from_split']}.jsonl"

    pools = defaultdict(list)
    with open(path, encoding="utf-8") as f:
        for line in f:
            rec = json.loads(line)
            if rec["meta"].get("is_fixed_version"):
                continue
            pools[(rec["meta"]["source"], rec["meta"]["label"])].append(rec)

    rng = random.Random(cfg["seed"])
    chosen = []
    for key in sorted(pools):
        pool = sorted(pools[key], key=lambda r: r["id"])   # sort first: same result on every machine
        rng.shuffle(pool)
        chosen += pool[:cfg["per_source_per_label"]]

    text = "".join(json.dumps(r, sort_keys=True) + "\n" for r in chosen)
    return chosen, hashlib.sha256(text.encode("utf-8")).hexdigest()


def load_or_create_bench_set(cfg: dict) -> list[dict]:
    """Create the set once; afterwards always load the saved file, so it can never drift."""
    folder = bench_dir()
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{cfg['set_name']}.jsonl"
    if not path.exists():
        records, sha = build_bench_set(cfg)
        with open(path, "w", encoding="utf-8") as f:
            for r in records:
                f.write(json.dumps(r, sort_keys=True) + "\n")
        (folder / f"{cfg['set_name']}.sha256").write_text(sha + "\n")
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f]
