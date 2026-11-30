"""Coverage report for the split dataset: sources, labels, languages, CWEs, localization.

  input : data/interim/clean.jsonl + data/interim/splits.json
  output: reports/dataset_report.md + reports/cwe_distribution.csv
"""
import csv
import json
import sys
from collections import Counter, defaultdict

from secslm.common.config import get_path
from secslm.common.logging_utils import get_logger
from secslm.data.cwe_catalog import load_catalog

log = get_logger("dataset_report")
SPLITS = ["train", "val", "test"]


def main() -> int:
    interim = get_path("interim_dir")
    splits = json.loads((interim / "splits.json").read_text(encoding="utf-8"))
    catalog = load_catalog()["entries"]

    by_source = defaultdict(Counter)    # (source) -> "split:label" counts
    by_lang = defaultdict(Counter)
    cwe_counts = defaultdict(Counter)   # cwe -> split -> count (vulnerable only)
    feature = defaultdict(Counter)      # split -> "vuln", "vuln_cwe", "vuln_lines"

    with open(interim / "clean.jsonl", encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            s = splits[r["sample_id"]]["split"]
            by_source[r["source_dataset"]][f"{s}:{r['label']}"] += 1
            by_lang[r["language"]][s] += 1
            if r["label"] == 1:
                feature[s]["vuln"] += 1
                if r["cwe_id"]:
                    feature[s]["vuln_cwe"] += 1
                    cwe_counts[r["cwe_id"]][s] += 1
                if r["flaw_lines"]:
                    feature[s]["vuln_lines"] += 1
            else:
                feature[s]["safe"] += 1

    lines = ["# Dataset Report", "", "## Records per source and split (vulnerable / not vulnerable)", "",
             "| Source | train | val | test |", "|---|---|---|---|"]
    for src, c in sorted(by_source.items()):
        cells = [f"{c[s + ':1']:,} / {c[s + ':0']:,}" for s in SPLITS]
        lines.append(f"| {src} | " + " | ".join(cells) + " |")

    lines += ["", "## Label and annotation coverage", "",
              "| Split | Vulnerable | Not vulnerable | % vulnerable | Vuln with CWE | Vuln with flaw lines |",
              "|---|---|---|---|---|---|"]
    for s in SPLITS:
        c = feature[s]
        total = c["vuln"] + c["safe"]
        pct = 100 * c["vuln"] / total if total else 0
        lines.append(f"| {s} | {c['vuln']:,} | {c['safe']:,} | {pct:.1f}% | {c['vuln_cwe']:,} | {c['vuln_lines']:,} |")

    lines += ["", "## Languages", "", "| Language | train | val | test |", "|---|---|---|---|"]
    for lang, c in sorted(by_lang.items(), key=lambda x: -sum(x[1].values())):
        lines.append(f"| {lang} | " + " | ".join(f"{c[s]:,}" for s in SPLITS) + " |")

    ranked = sorted(cwe_counts.items(), key=lambda x: -sum(x[1].values()))
    unseen = [cwe for cwe, c in ranked if c["test"] and not c["train"]]
    total_vuln_cwe = sum(sum(c.values()) for _, c in ranked)
    top10 = sum(sum(c.values()) for _, c in ranked[:10])
    lines += ["", "## CWE distribution (vulnerable samples)", "",
              f"- Distinct CWEs: {len(ranked)}",
              f"- Top 10 CWEs cover {100 * top10 / max(total_vuln_cwe, 1):.1f}% of CWE-labelled samples",
              f"- CWEs in test but never in train: {len(unseen)} {unseen[:15]}",
              "", "| CWE | Name | train | val | test |", "|---|---|---|---|---|"]
    for cwe, c in ranked[:30]:
        name = catalog.get(cwe, {}).get("name", "")
        lines.append(f"| {cwe} | {name} | " + " | ".join(f"{c[s]:,}" for s in SPLITS) + " |")
    lines.append(f"\nFull list: reports/cwe_distribution.csv")

    reports = get_path("reports_dir")
    with open(reports / "cwe_distribution.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["cwe", "name", "train", "val", "test", "total"])
        for cwe, c in ranked:
            w.writerow([cwe, catalog.get(cwe, {}).get("name", ""), c["train"], c["val"], c["test"], sum(c.values())])

    (reports / "dataset_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    log.info("Wrote reports/dataset_report.md and reports/cwe_distribution.csv")
    return 0


if __name__ == "__main__":
    sys.exit(main())
