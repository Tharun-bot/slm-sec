"""Apply cleaning rules and remove exact duplicates.

  input : data/interim/unified.jsonl
  output: data/interim/clean.jsonl  +  reports/cleaning_report.md

Pass 1: apply rules, write survivors to a temp file, remember the best copy of every fingerprint.
Pass 2: write only the chosen copy of each fingerprint, dropping code that has conflicting labels.
"""
import json
import sys
from collections import Counter, defaultdict

from secslm.common.config import get_path
from secslm.common.logging_utils import get_logger
from secslm.data.cwe_catalog import load_catalog
from secslm.data.quality import apply_rules, code_fingerprint, info_score, load_dataset_config

log = get_logger("clean_dataset")


def main() -> int:
    cfg = load_dataset_config()
    catalog = load_catalog()["entries"]
    interim = get_path("interim_dir")
    in_path = interim / "unified.jsonl"
    tmp_path = interim / "rules_passed.tmp.jsonl"
    out_path = interim / "clean.jsonl"
    priority = cfg["dedup"]["source_priority"]

    dropped = defaultdict(Counter)   # source -> reason -> count
    fixed = defaultdict(Counter)     # source -> note -> count
    input_count = Counter()

    # fingerprint -> {"labels": set, "best": (score, sample_id), "sources": Counter}
    groups = {}

    # ---------- pass 1: rules ----------
    with open(in_path, encoding="utf-8") as fin, open(tmp_path, "w", encoding="utf-8") as tmp:
        for line in fin:
            rec = json.loads(line)
            src = rec["source_dataset"]
            input_count[src] += 1

            rec, reason, note = apply_rules(rec, catalog, cfg["cleaning"])
            if rec is None:
                dropped[src][reason] += 1
                continue
            if note:
                fixed[src][note] += 1

            fp = code_fingerprint(rec["code"])
            rec["fingerprint"] = fp
            g = groups.setdefault(fp, {"labels": set(), "best": None, "size": 0})
            g["labels"].add(rec["label"])
            g["size"] += 1
            score = (info_score(rec, priority), rec["sample_id"])
            if g["best"] is None or score > g["best"]:
                g["best"] = score
            tmp.write(json.dumps(rec, ensure_ascii=False) + "\n")

    log.info("Pass 1 done: %d records in, %d distinct fingerprints", sum(input_count.values()), len(groups))

    # ---------- pass 2: exact duplicates and label conflicts ----------
    output_count = Counter()
    with open(tmp_path, encoding="utf-8") as tmp, open(out_path, "w", encoding="utf-8") as fout:
        for line in tmp:
            rec = json.loads(line)
            src = rec["source_dataset"]
            g = groups[rec.pop("fingerprint")]

            if len(g["labels"]) > 1:
                dropped[src]["label conflict (same code labelled 0 and 1)"] += 1
                continue
            if g["best"][1] != rec["sample_id"]:
                dropped[src]["exact duplicate"] += 1
                continue
            fout.write(json.dumps(rec, ensure_ascii=False) + "\n")
            output_count[src] += 1
            output_count[f"{src}:label_{rec['label']}"] += 1
    tmp_path.unlink()

    write_report(input_count, dropped, fixed, output_count)
    log.info("Wrote %d records to %s", sum(output_count[s] for s in input_count), out_path)
    return 0


def write_report(input_count, dropped, fixed, output_count) -> None:
    sources = sorted(input_count)
    lines = ["# Cleaning Report", "",
             "| Source | In | Dropped | Out | Out vulnerable | Out not vulnerable |",
             "|---|---|---|---|---|---|"]
    for s in sources:
        d = sum(dropped[s].values())
        lines.append(f"| {s} | {input_count[s]:,} | {d:,} | {output_count[s]:,} | "
                     f"{output_count[s + ':label_1']:,} | {output_count[s + ':label_0']:,} |")
    total_in = sum(input_count.values())
    total_out = sum(output_count[s] for s in sources)
    lines.append(f"| **all** | {total_in:,} | {total_in - total_out:,} | {total_out:,} | "
                 f"{sum(output_count[s + ':label_1'] for s in sources):,} | "
                 f"{sum(output_count[s + ':label_0'] for s in sources):,} |")

    lines += ["", "## Why records were dropped", "", "| Source | Reason | Count |", "|---|---|---|"]
    for s in sources:
        for reason, n in dropped[s].most_common():
            lines.append(f"| {s} | {reason} | {n:,} |")

    lines += ["", "## Records kept but changed", "", "| Source | Change | Count |", "|---|---|---|"]
    for s in sources:
        for note, n in fixed[s].most_common():
            lines.append(f"| {s} | {note} | {n:,} |")

    path = get_path("reports_dir") / "cleaning_report.md"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    log.info("Report written to %s", path)


if __name__ == "__main__":
    sys.exit(main())
