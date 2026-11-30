"""Turn raw model text into an Analysis (or a clear reason why we could not)."""
import json
import re

from pydantic import ValidationError

from secslm.sft.contract import Analysis

THINK = re.compile(r"<think>.*?</think>", re.S)   # some models write their reasoning first
VERDICT = re.compile(r'"vulnerable"\s*:\s*(true|false)', re.I)


def first_json_object(text: str) -> str | None:
    """Return the first balanced {...} in text, respecting strings, or None."""
    start = text.find("{")
    while start != -1:
        depth, in_str, escaped = 0, False, False
        for i in range(start, len(text)):
            c = text[i]
            if in_str:
                if escaped:
                    escaped = False
                elif c == "\\":
                    escaped = True
                elif c == '"':
                    in_str = False
            elif c == '"':
                in_str = True
            elif c == "{":
                depth += 1
            elif c == "}":
                depth -= 1
                if depth == 0:
                    return text[start:i + 1]
        start = text.find("{", start + 1)   # unbalanced: try the next '{'
    return None


def _verdict_only(cleaned: str, reason: str) -> dict:
    """Broken JSON, but the model clearly started with "vulnerable": true/false.
    We keep that verdict for detection metrics only."""
    m = VERDICT.search(cleaned)
    if m:
        return {"status": "verdict_only", "reason": reason, "vulnerable": m.group(1).lower() == "true",
                "analysis": None}
    return {"status": "invalid", "reason": reason, "vulnerable": None, "analysis": None}


def parse_output(text: str) -> dict:
    """status is one of:
         ok            valid JSON that matches the output contract
         schema_error  valid JSON with a usable "vulnerable" true/false, but not the full contract
         verdict_only  broken JSON, but a "vulnerable": true/false could still be read
         invalid       no usable answer
    'vulnerable' is filled for everything except invalid (used for detection metrics);
    'analysis' only for ok (used for CWE and line metrics)."""
    cleaned = THINK.sub("", text or "").strip()
    candidate = first_json_object(cleaned)
    if candidate is None:
        return _verdict_only(cleaned, "no complete JSON object")
    try:
        data = json.loads(candidate)
    except json.JSONDecodeError as e:
        return _verdict_only(cleaned, f"bad JSON: {e.msg}")

    try:
        analysis = Analysis.model_validate(data)
        return {"status": "ok", "reason": None, "vulnerable": analysis.vulnerable,
                "analysis": analysis.model_dump()}
    except ValidationError as e:
        vuln = data.get("vulnerable") if isinstance(data, dict) else None
        if isinstance(vuln, bool):
            return {"status": "schema_error", "reason": e.errors()[0]["msg"], "vulnerable": vuln, "analysis": None}
        return _verdict_only(cleaned, e.errors()[0]["msg"])
