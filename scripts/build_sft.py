"""Turn a dataset release into chat-format training / evaluation records.

  input : data/releases/<release>/{train,val,test}.jsonl
  output: data/sft/<output_version>/{train,val,test}.jsonl, manifest.json + reports/sft_stats.md
"""
import json
import random
import sys
from collections import Counter, defaultdict

from secslm.common.config import get_path
from secslm.common.logging_utils import get_logger
from secslm.data.cwe_catalog import load_catalog
from secslm.data.quality import load_dataset_config
from secslm.sft.prompt import build_messages
from secslm.sft.targets import build_answer

log = get_logger("build_sft")
SPLITS = ["train", "val", "test"]


def read_split(path, max_chars: int, skipped: Counter) -> list[dict]:
    keep = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            rec = json.loads(line)
            if len(rec["code"]) > max_chars:
                skipped[rec["source_dataset"]] += 1
                continue
            keep.append(rec)
    return keep


def fixed_version_of(rec: dict) -> dict:
    """The fixed function as its own not-vulnerable sample (same split group, so no leak)."""
    return {**rec, "sample_id": rec["sample_id"] + "-fixed", "code": rec["fixed_code"], "label": 0,
            "cwe_id": None, "flaw_lines": [], "fixed_code": None, "is_fixed_version": True}


def balance_train(records: list[dict], cfg: dict, rng: random.Random) -> list[dict]:
    by_source = defaultdict(lambda: {"vuln": [], "safe": []})
    for r in records:
        by_source[r["source_dataset"]]["vuln" if r["label"] == 1 else "safe"].append(r)

    chosen = []
    for source, pools in sorted(by_source.items()):
        vuln, safe = pools["vuln"], pools["safe"]
        rng.shuffle(vuln)
        rng.shuffle(safe)
        cap = cfg["max_vulnerable_per_source"].get(source)
        if cap:
            vuln = vuln[:cap]

        fixed = []
        if cfg["add_fixed_versions"]:
            fixed = [fixed_version_of(r) for r in vuln if r.get("fixed_code")]

        want_safe = int(len(vuln) * cfg["safe_per_vulnerable"])
        n_fixed = min(len(fixed), int(want_safe * cfg["max_fixed_share"]))
        safe = fixed[:n_fixed] + safe[:want_safe - n_fixed]
        log.info("train %-16s vulnerable %6d | not vulnerable %6d (of which fixed versions %d)",
                 source, len(vuln), len(safe), n_fixed)
        chosen += vuln + safe

    rng.shuffle(chosen)
    return chosen


def to_chat(rec: dict, catalog: dict) -> dict:
    answer = build_answer(rec, catalog)
    return {
        "id": rec["sample_id"],
        "messages": build_messages(rec["code"], rec["language"], answer.model_dump_json()),
        "meta": {
            "source": rec["source_dataset"],
            "language": rec["language"],
            "label": rec["label"],
            "cwe": rec.get("cwe_id"),
            "flaw_lines": rec.get("flaw_lines") or [],
            "split_group": rec.get("split_group"),
            "is_fixed_version": rec.get("is_fixed_version", False),
        },
    }


def main() -> int:
    cfg = load_dataset_config()["sft"]
    catalog = load_catalog()["entries"]
    release_dir = get_path("releases_dir") / cfg["release"]
    out_dir = get_path("data_dir") / "sft" / cfg["output_version"]
    out_dir.mkdir(parents=True, exist_ok=True)
    rng = random.Random(cfg["seed"])

    release_manifest = json.loads((release_dir / "manifest.json").read_text(encoding="utf-8"))
    stats = {}
    for split in SPLITS:
        skipped = Counter()
        records = read_split(release_dir / f"{split}.jsonl", cfg["max_code_chars"], skipped)
        if split == "train":
            records = balance_train(records, cfg["train"], rng)
        # val/test keep their natural distribution; slice 5 picks evaluation subsets from them

        counts = Counter()
        with open(out_dir / f"{split}.jsonl", "w", encoding="utf-8") as f:
            for rec in records:
                f.write(json.dumps(to_chat(rec, catalog), ensure_ascii=False) + "\n")
                counts[f"label_{rec['label']}"] += 1
                counts[f"{rec['source_dataset']}:{rec['label']}"] += 1
                if rec["label"] == 1:
                    counts["with_cwe"] += bool(rec.get("cwe_id"))
                    counts["with_lines"] += bool(rec.get("flaw_lines"))
        stats[split] = {"written": dict(counts), "skipped_too_long": dict(skipped)}
        log.info("%s: %d records (%d vulnerable), %d skipped as too long",
                 split, counts["label_0"] + counts["label_1"], counts["label_1"], sum(skipped.values()))

    manifest = {"from_release": cfg["release"],
                "release_files": release_manifest["files"],
                "sft_config": cfg,
                "stats": stats}
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    write_report(stats)
    log.info("Wrote %s", out_dir)
    return 0


def write_report(stats: dict) -> None:
    sources = sorted({k.split(":")[0] for s in stats.values() for k in s["written"] if ":" in k})
    lines = ["# SFT Records", "", "| Split | Source | Vulnerable | Not vulnerable | Skipped (too long) |",
             "|---|---|---|---|---|"]
    for split in SPLITS:
        w, sk = stats[split]["written"], stats[split]["skipped_too_long"]
        for src in sources:
            lines.append(f"| {split} | {src} | {w.get(src + ':1', 0):,} | {w.get(src + ':0', 0):,} | {sk.get(src, 0):,} |")
        lines.append(f"| **{split}** | all | {w.get('label_1', 0):,} | {w.get('label_0', 0):,} | "
                     f"{sum(sk.values()):,} |")
    lines += ["", "| Split | Vulnerable with CWE | Vulnerable with lines |", "|---|---|---|"]
    for split in SPLITS:
        w = stats[split]["written"]
        lines.append(f"| {split} | {w.get('with_cwe', 0):,} | {w.get('with_lines', 0):,} |")
    path = get_path("reports_dir") / "sft_stats.md"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    sys.exit(main())
