"""Builds the expected answer (the training target) for one dataset record."""
import re

from secslm.sft.contract import Analysis, Finding

MAX_EVIDENCE_LINES = 5
SENTENCE_END = re.compile(r"(?<=[.!?])\s")


def first_sentences(text: str | None, max_chars: int) -> str | None:
    """Whole sentences from the start of text, up to max_chars."""
    if not text:
        return None
    out = ""
    for sentence in SENTENCE_END.split(text.strip()):
        if out and len(out) + len(sentence) + 1 > max_chars:
            break
        out = f"{out} {sentence}".strip()
    return out[:max_chars] if out else None


def build_answer(rec: dict, catalog: dict) -> Analysis:
    if rec["label"] == 0:
        return Analysis(vulnerable=False, findings=[])

    code_lines = rec["code"].split("\n")
    lines = rec.get("flaw_lines") or []
    evidence = None
    if lines:
        shown = lines[:MAX_EVIDENCE_LINES]
        evidence = "\n".join(f"Line {n}: {code_lines[n - 1].strip()}" for n in shown)

    cwe = rec.get("cwe_id")
    entry = catalog.get(cwe) if cwe else None
    name = entry["name"] if entry else None
    # root cause and remediation come from MITRE's own text for the CWE: honest, but generic
    root_cause = first_sentences(entry["description"], 300) if entry else None
    remediation = first_sentences(entry["mitigations"][0], 300) if entry and entry["mitigations"] else None

    finding = Finding(cwe=cwe, name=name, lines=lines, evidence=evidence,
                      root_cause=root_cause, remediation=remediation)
    return Analysis(vulnerable=True, findings=[finding])
