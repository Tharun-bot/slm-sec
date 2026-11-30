"""Compute metrics for every model that has benchmark predictions and write the comparison report.

  python scripts/compare_models.py
Output: reports/benchmark_<set>.md and .json
"""
import json
import sys
from collections import defaultdict

import yaml

from secslm.bench.benchset import bench_dir
from secslm.bench.metrics import compute_metrics
from secslm.bench.parse import parse_output
from secslm.bench.models import MODELS_FILE, load_models
from secslm.common.config import get_path
from secslm.common.logging_utils import get_logger
from secslm.data.cwe_catalog import load_catalog

log = get_logger("compare_models")


def pct(x) -> str:
    return "-" if x is None else f"{100 * x:.1f}%"


def selection_scores(results: dict, weights: dict) -> dict:
    fastest = max((r["overall"]["samples_per_second"] or 0) for r in results.values()) or 1
    scores = {}
    for name, r in results.items():
        o = r["overall"]
        parts = {
            "detection_mcc": max(0.0, o["detection_mcc"] or 0),
            "cwe_family_accuracy": o["cwe_family_accuracy"] or 0,
            "localization_near_f1": o["localization_near_f1"] or 0,
            "format_ok_rate": o["format_ok_rate"] or 0,
            "speed": (o["samples_per_second"] or 0) / fastest,
        }
        scores[name] = sum(weights[k] * v for k, v in parts.items())
    return scores


def main() -> int:
    cfg = yaml.safe_load(open(MODELS_FILE, encoding="utf-8"))["benchmark"]
    catalog = load_catalog()["entries"]
    folder = bench_dir() / cfg["set_name"]
    files = sorted(folder.glob("*.jsonl"))
    if not files:
        log.error("No predictions in %s. Run scripts/run_benchmark.py first.", folder)
        return 1

    specs = {m["name"]: m for m in load_models(only_enabled=False)}
    results = {}
    for path in files:
        rows = [json.loads(line) for line in open(path, encoding="utf-8")]
        for r in rows:
            # always re-parse the saved raw text, so every model is scored by the CURRENT parser
            if r["text"]:
                r["parsed"] = parse_output(r["text"])
        by_source = defaultdict(list)
        for r in rows:
            by_source[r["meta"]["source"]].append(r)
        results[path.stem] = {
            "overall": compute_metrics(rows, catalog, cfg["near_lines"]),
            "by_source": {s: compute_metrics(rs, catalog, cfg["near_lines"]) for s, rs in sorted(by_source.items())},
        }

    scores = selection_scores(results, cfg["score_weights"])
    ranked = sorted(results, key=lambda n: -scores[n])

    # trivial baselines on the same samples: any real model must beat these
    any_rows = [json.loads(line) for line in open(files[0], encoding="utf-8")]
    baselines = {}
    for name, verdict in (("always 'vulnerable'", True), ("always 'safe'", False)):
        fake = [{**r, "parsed": {"status": "ok", "vulnerable": verdict, "analysis": None},
                 "seconds": 0.0, "output_tokens": 0} for r in any_rows]
        baselines[name] = compute_metrics(fake, catalog, cfg["near_lines"])

    lines = [f"# Benchmark: {cfg['set_name']} ({cfg['from_split']} split)", "",
             f"Samples per model: {results[ranked[0]]['overall']['samples']}. "
             f"Weights: {cfg['score_weights']}", "",
             "## Overall", "",
             "| Model | Params | Score | Format ok | Answered | Det. P | Det. R | Det. F1 | Det. MCC | FPR | "
             "CWE exact | CWE family | Loc. exact hit | Loc. near F1 | s/sample | p95 s | out tokens |",
             "|---" * 17 + "|"]
    for name, o in baselines.items():
        lines.append(f"| *baseline: {name}* | - | - | - | - | {pct(o['detection_precision'])} | "
                     f"{pct(o['detection_recall'])} | {pct(o['detection_f1'])} | {o['detection_mcc']:.3f} | "
                     f"{pct(o['false_positive_rate'])} | - | - | - | - | - | - | - |")
    for n in ranked:
        o = results[n]["overall"]
        params = specs.get(n, {}).get("params_b", "?")
        lines.append(f"| {n} | {params}B | {scores[n]:.3f} | {pct(o['format_ok_rate'])} | {pct(o['answer_rate'])} | "
                     f"{pct(o['detection_precision'])} | {pct(o['detection_recall'])} | {pct(o['detection_f1'])} | "
                     f"{o['detection_mcc']:.3f} | {pct(o['false_positive_rate'])} | {pct(o['cwe_exact_accuracy'])} | "
                     f"{pct(o['cwe_family_accuracy'])} | {pct(o['localization_exact_hit'])} | "
                     f"{pct(o['localization_near_f1'])} | {o['seconds_per_sample']:.2f} | "
                     f"{o['p95_seconds']:.2f} | {o['mean_output_tokens']:.0f} |")

    lines += ["", "## Detection MCC / false-positive rate by source", ""]
    sources = sorted({s for r in results.values() for s in r["by_source"]})
    lines += ["| Model | " + " | ".join(sources) + " |", "|---" * (len(sources) + 1) + "|"]
    for n in ranked:
        cells = []
        for s in sources:
            b = results[n]["by_source"].get(s)
            cells.append(f"{b['detection_mcc']:.2f} / {pct(b['false_positive_rate'])}" if b else "-")
        lines.append(f"| {n} | " + " | ".join(cells) + " |")

    lines += ["", "## Output status counts", ""]
    for n in ranked:
        lines.append(f"- {n}: {results[n]['overall']['status_counts']}")

    report = get_path("reports_dir") / f"benchmark_{cfg['set_name']}.md"
    report.write_text("\n".join(lines) + "\n", encoding="utf-8")
    (report.with_suffix(".json")).write_text(json.dumps({"scores": scores, "results": results}, indent=2))
    print("\n".join(lines))
    log.info("Wrote %s", report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
