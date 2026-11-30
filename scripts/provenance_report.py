"""Write reports/provenance.md and reports/provenance.csv from sources.yaml + manifest.json.
This is the document Legal/IP reviews before a dataset may be used for training."""
import csv
import sys
from datetime import datetime, timezone

from secslm.common.config import get_path
from secslm.common.logging_utils import get_logger
from secslm.data.manifest import load_manifest
from secslm.data.sources import load_sources

log = get_logger("provenance")


def human_size(n: int) -> str:
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024:
            return f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} PB"


def main() -> int:
    sources = load_sources(only_enabled=False)
    manifest = load_manifest()["sources"]
    reports = get_path("reports_dir")
    reports.mkdir(parents=True, exist_ok=True)

    rows = []
    for s in sources:
        files = manifest.get(s["name"], {}).get("files", {})
        total = sum(f["size"] for f in files.values())
        refs = sorted({f["resolved_ref"] for f in files.values()})
        rows.append({
            "name": s["name"],
            "enabled": s.get("enabled", True),
            "downloaded": bool(files),
            "files": len(files),
            "total_size": human_size(total) if files else "-",
            "version": "; ".join(refs) if refs else "-",
            "license": s["license"],
            "license_status": s["license_status"],
            "homepage": s["homepage"],
            "mirror_note": s.get("mirror_note", ""),
            "citation": s["citation"],
        })

    with open(reports / "provenance.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        "# Dataset Provenance and License Report",
        "",
        f"Generated: {now}",
        "",
        "Only sources with license_status = **cleared** may be used in training data.",
        "",
        "| Source | Downloaded | Size | Exact version | License | Status |",
        "|---|---|---|---|---|---|",
    ]
    for r in rows:
        lines.append(f"| {r['name']} | {'yes' if r['downloaded'] else 'no'} | {r['total_size']} | "
                     f"`{r['version']}` | {r['license']} | **{r['license_status']}** |")

    lines += ["", "## Details", ""]
    for r in rows:
        lines += [f"### {r['name']}", f"- Homepage: {r['homepage']}"]
        if r["mirror_note"]:
            lines.append(f"- Note: {r['mirror_note']}")
        lines += [f"- Citation: {r['citation']}", ""]
        for rel, f in manifest.get(r["name"], {}).get("files", {}).items():
            lines.append(f"  - `{rel}`: {human_size(f['size'])}, sha256 `{f['sha256']}`, "
                         f"downloaded {f['downloaded_at']}")
        lines.append("")

    blocked = [r["name"] for r in rows if r["license_status"] != "cleared"]
    lines += ["## Not yet cleared for training", ""]
    lines += [f"- {b}" for b in blocked] if blocked else ["- none"]

    (reports / "provenance.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    log.info("Wrote %s and provenance.csv (%d sources, %d not cleared)",
             reports / "provenance.md", len(rows), len(blocked))
    return 0


if __name__ == "__main__":
    sys.exit(main())