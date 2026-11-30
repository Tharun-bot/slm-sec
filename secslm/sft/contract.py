"""The output contract: the exact JSON the model must produce.

Training answers, evaluation parsing (slice 5) and the scanning engine (slice 8) all use
these same classes, so the format is defined in exactly one place.
"""
from pydantic import BaseModel, ConfigDict, model_validator


class Finding(BaseModel):
    model_config = ConfigDict(extra="forbid")

    cwe: str | None            # e.g. "CWE-89", or null when the weakness type is unknown
    name: str | None           # CWE name
    lines: list[int]           # line numbers as shown in the prompt (may be empty)
    evidence: str | None       # the code on those lines
    root_cause: str | None
    remediation: str | None


class Analysis(BaseModel):
    model_config = ConfigDict(extra="forbid")

    vulnerable: bool
    findings: list[Finding]

    @model_validator(mode="after")
    def findings_match_verdict(self):
        if self.vulnerable and not self.findings:
            raise ValueError("vulnerable=true needs at least one finding")
        if not self.vulnerable and self.findings:
            raise ValueError("vulnerable=false must have no findings")
        return self


# Shown to the model in the system prompt. Kept short: every token here is repeated in every sample.
SCHEMA_TEXT = (
    '{"vulnerable": true|false, "findings": [{"cwe": "CWE-<id>"|null, "name": string|null, '
    '"lines": [int], "evidence": string|null, "root_cause": string|null, "remediation": string|null}]}'
)
