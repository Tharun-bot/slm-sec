"""All benchmark metrics, computed from saved predictions."""
import math
from collections import Counter


def ratio(a: float, b: float) -> float | None:
    return a / b if b else None


def f1(p: float | None, r: float | None) -> float | None:
    if not p or not r:
        return 0.0 if p is not None and r is not None else None
    return 2 * p * r / (p + r)


def mcc(tp: int, fp: int, tn: int, fn: int) -> float | None:
    """Matthews correlation: 0 = no better than guessing, 1 = perfect, -1 = always wrong.
    Unlike F1 it cannot be gamed by answering 'vulnerable' to everything."""
    denom = math.sqrt((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn))
    return (tp * tn - fp * fn) / denom if denom else 0.0


def related_cwes(cwe: str, catalog: dict) -> set[str]:
    """The CWE itself, its parents and its children (one step in MITRE's research view)."""
    related = {cwe}
    related.update(catalog.get(cwe, {}).get("parents", []))
    related.update(c for c, e in catalog.items() if cwe in e.get("parents", []))
    return related


def compute_metrics(rows: list[dict], catalog: dict, near: int) -> dict:
    """rows: one per benchmark sample, with gold meta + parsed prediction + timing."""
    m = Counter()
    status = Counter()
    seconds, out_tokens = [], []
    loc_p, loc_r = [], []

    for r in rows:
        gold = r["meta"]
        pred_v = r["parsed"]["vulnerable"]
        status[r["parsed"]["status"]] += 1
        seconds.append(r["seconds"])
        out_tokens.append(r["output_tokens"])

        # detection: a missing answer counts as wrong in both directions
        if gold["label"] == 1:
            m["tp" if pred_v is True else "fn"] += 1
        else:
            m["tn" if pred_v is False else "fp"] += 1

        if gold["label"] != 1:
            continue
        findings = (r["parsed"]["analysis"] or {}).get("findings", []) if pred_v else []

        # CWE: only gold-vulnerable samples that have a gold CWE
        if gold["cwe"]:
            m["cwe_total"] += 1
            predicted = {f["cwe"] for f in findings if f.get("cwe")}
            if gold["cwe"] in predicted:
                m["cwe_exact"] += 1
            if predicted & related_cwes(gold["cwe"], catalog):
                m["cwe_family"] += 1

        # localization: only gold-vulnerable samples that have flaw lines
        if gold["flaw_lines"]:
            m["loc_total"] += 1
            gold_lines = set(gold["flaw_lines"])
            pred_lines = {ln for f in findings for ln in f.get("lines", [])}
            if pred_lines & gold_lines:
                m["loc_hit_exact"] += 1

            def is_near(a, targets):
                return any(abs(a - t) <= near for t in targets)

            if any(is_near(ln, gold_lines) for ln in pred_lines):
                m["loc_hit_near"] += 1
            # precision punishes "flag every line"; recall rewards finding each flaw line
            loc_p.append(ratio(sum(is_near(ln, gold_lines) for ln in pred_lines), len(pred_lines)) or 0.0)
            loc_r.append(ratio(sum(is_near(g, pred_lines) for g in gold_lines), len(gold_lines)) or 0.0)

    n = len(rows)
    precision = ratio(m["tp"], m["tp"] + m["fp"])
    recall = ratio(m["tp"], m["tp"] + m["fn"])
    loc_precision = sum(loc_p) / len(loc_p) if loc_p else None
    loc_recall = sum(loc_r) / len(loc_r) if loc_r else None
    seconds_sorted = sorted(seconds)
    total_seconds = sum(seconds)

    return {
        "samples": n,
        "format_ok_rate": ratio(status["ok"], n),
        "answer_rate": ratio(n - status["invalid"], n),
        "status_counts": dict(status),
        "detection_precision": precision,
        "detection_recall": recall,
        "detection_f1": f1(precision, recall),
        "detection_mcc": mcc(m["tp"], m["fp"], m["tn"], m["fn"]),
        "false_positive_rate": ratio(m["fp"], m["fp"] + m["tn"]),
        "accuracy": ratio(m["tp"] + m["tn"], n),
        "confusion": {k: m[k] for k in ("tp", "fp", "tn", "fn")},
        "cwe_samples": m["cwe_total"],
        "cwe_exact_accuracy": ratio(m["cwe_exact"], m["cwe_total"]),
        "cwe_family_accuracy": ratio(m["cwe_family"], m["cwe_total"]),
        "loc_samples": m["loc_total"],
        "localization_exact_hit": ratio(m["loc_hit_exact"], m["loc_total"]),
        "localization_near_hit": ratio(m["loc_hit_near"], m["loc_total"]),
        "localization_near_precision": loc_precision,
        "localization_near_recall": loc_recall,
        "localization_near_f1": f1(loc_precision, loc_recall),
        "seconds_per_sample": ratio(total_seconds, n),
        "p50_seconds": seconds_sorted[n // 2] if n else None,
        "p95_seconds": seconds_sorted[min(n - 1, int(n * 0.95))] if n else None,
        "samples_per_second": ratio(n, total_seconds),
        "mean_output_tokens": ratio(sum(out_tokens), n),
    }
