"""Merge every adapter output into data/interim/unified.jsonl and write a summary report.

  python scripts/merge_adapters.py
"""
import json
import sys
from collections import Counter, defaultdict

from secslm.common.config import get_path
from secslm.common.logging_utils import get_logger
from secslm.data.adapters import ADAPTERS
from secslm.data.cwe_catalog import load_catalog

log = get_logger("merge")


def main() -> int:
    adapters_dir = get_path("adapters_dir")
    out_path = get_path("interim_dir") / "unified.jsonl"
    catalog = load_catalog()["entries"]

    per_source = defaultdict(Counter)
    languages = defaultdict(Counter)
    seen_ids = set()
    missing_sources = []

    with open(out_path, "w", encoding="utf-8") as out:
        for source in sorted(ADAPTERS):
            path = adapters_dir / f"{source}.jsonl"
            if not path.exists():
                missing_sources.append(source)
                continue
            with open(path, encoding="utf-8") as f:
                for line in f:
                    rec = json.loads(line)
                    if rec["sample_id"] in seen_ids:
                        raise ValueError(f"sample_id {rec['sample_id']} appears in two sources")
                    seen_ids.add(rec["sample_id"])

                    # add the human-readable weakness name from the catalog when we know it
                    entry = catalog.get(rec["cwe_id"]) if rec["cwe_id"] else None
                    if entry and not rec.get("vulnerability_type"):
                        rec["vulnerability_type"] = entry["name"]

                    c = per_source[source]
                    c["total"] += 1
                    c[f"label_{rec['label']}"] += 1
                    if rec["label"] == 1:
                        c["cwe"] += bool(rec["cwe_id"])
                        c["cwe_in_catalog"] += bool(entry)
                        c["lines"] += bool(rec["flaw_lines"])
                    languages[source][rec["language"]] += 1
                    out.write(json.dumps(rec, ensure_ascii=False) + "\n")

    if missing_sources:
        log.warning("No adapter output yet for: %s (run scripts/run_adapters.py)", ", ".join(missing_sources))

    # summary report
    rows = ["# Unified Dataset Summary (before cleaning)", "",
            "| Source | Total | Vulnerable | Not vulnerable | % vuln | Vuln with CWE | CWE in catalog | Vuln with lines | Languages |",
            "|---|---|---|---|---|---|---|---|---|"]
    totals = Counter()
    for source, c in sorted(per_source.items()):
        pct = 100 * c["label_1"] / c["total"] if c["total"] else 0
        langs = ", ".join(f"{k} {v}" for k, v in languages[source].most_common())
        rows.append(f"| {source} | {c['total']:,} | {c['label_1']:,} | {c['label_0']:,} | {pct:.1f}% | "
                    f"{c['cwe']:,} | {c['cwe_in_catalog']:,} | {c['lines']:,} | {langs} |")
        totals.update(c)
    pct = 100 * totals["label_1"] / totals["total"] if totals["total"] else 0
    rows.append(f"| **all** | {totals['total']:,} | {totals['label_1']:,} | {totals['label_0']:,} | {pct:.1f}% | "
                f"{totals['cwe']:,} | {totals['cwe_in_catalog']:,} | {totals['lines']:,} | |")

    report = get_path("reports_dir") / "unified_summary.md"
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text("\n".join(rows) + "\n", encoding="utf-8")
    print("\n".join(rows))
    log.info("Wrote %d records to %s and summary to %s", totals["total"], out_path, report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
