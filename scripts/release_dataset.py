"""Write a versioned, checksummed dataset release.

  python scripts/release_dataset.py                       # only license-cleared sources
  python scripts/release_dataset.py --include-uncleared   # all sources, release is tagged -dev

  output: data/releases/v<version>[-dev]/{train,val,test}.jsonl, manifest.json, DATACARD.md
"""
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone

from secslm.common.config import PROJECT_ROOT, get_path
from secslm.common.logging_utils import get_logger
from secslm.data.cwe_catalog import load_catalog
from secslm.data.manifest import load_manifest
from secslm.data.quality import load_dataset_config
from secslm.data.sources import load_sources

log = get_logger("release_dataset")
SPLITS = ["train", "val", "test"]


def sha256_of(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(1024 * 1024):
            h.update(chunk)
    return h.hexdigest()


def git_commit() -> str | None:
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=PROJECT_ROOT, capture_output=True,
                              text=True, check=True).stdout.strip()
    except (subprocess.SubprocessError, OSError):
        return None


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--include-uncleared", action="store_true",
                        help="include sources whose license_status is not 'cleared' (release gets a -dev tag)")
    parser.add_argument("--force", action="store_true", help="overwrite an existing release folder")
    args = parser.parse_args()

    cfg = load_dataset_config()
    status = {s["name"]: s["license_status"] for s in load_sources(only_enabled=False)}
    interim = get_path("interim_dir")
    splits = json.loads((interim / "splits.json").read_text(encoding="utf-8"))

    # which sources are actually in the data?
    present = set()
    with open(interim / "clean.jsonl", encoding="utf-8") as f:
        for line in f:
            present.add(json.loads(line)["source_dataset"])
    uncleared = sorted(s for s in present if status.get(s) != "cleared")
    rejected = sorted(s for s in present if status.get(s) == "rejected")

    included = set(present) - set(rejected)
    if not args.include_uncleared:
        included -= set(uncleared)
    if not included:
        log.error("No license-cleared sources. Uncleared: %s. Use --include-uncleared for a -dev release.", uncleared)
        return 1

    dev = any(status.get(s) != "cleared" for s in included)
    version = f"v{cfg['version']}" + ("-dev" if dev else "")
    out_dir = get_path("releases_dir") / version
    if out_dir.exists():
        if not args.force:
            log.error("%s already exists. A release must not change silently; use --force to rebuild it.", out_dir)
            return 1
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)

    # write the split files
    counts = defaultdict(Counter)
    files = {s: open(out_dir / f"{s}.jsonl", "w", encoding="utf-8") for s in SPLITS}
    try:
        with open(interim / "clean.jsonl", encoding="utf-8") as f:
            for line in f:
                rec = json.loads(line)
                if rec["source_dataset"] not in included:
                    continue
                a = splits[rec["sample_id"]]
                rec["split"], rec["split_group"] = a["split"], a["group"]
                files[a["split"]].write(json.dumps(rec, ensure_ascii=False) + "\n")
                counts[a["split"]][f"label_{rec['label']}"] += 1
                counts[a["split"]][rec["source_dataset"]] += 1
    finally:
        for fh in files.values():
            fh.close()

    raw = load_manifest()["sources"]
    catalog = load_catalog()
    manifest = {
        "name": "secslm-security-dataset",
        "version": version,
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "code_commit": git_commit(),
        "files": {f"{s}.jsonl": {"sha256": sha256_of(out_dir / f"{s}.jsonl"),
                                 "records": counts[s]["label_0"] + counts[s]["label_1"],
                                 "vulnerable": counts[s]["label_1"]} for s in SPLITS},
        "sources": {s: {"license_status": status.get(s),
                        "versions": sorted({f["resolved_ref"] for f in raw.get(s, {}).get("files", {}).values()})}
                    for s in sorted(included)},
        "excluded_sources": {s: status.get(s) for s in sorted(present - included)},
        "cwe_catalog": {"version": catalog["version"], "date": catalog["date"]},
        "dataset_config": cfg,
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    write_datacard(out_dir, manifest, counts, dev)
    log.info("Release %s written to %s", version, out_dir)
    return 0


def write_datacard(out_dir, manifest, counts, dev: bool) -> None:
    lines = [f"# Data Card: {manifest['name']} {manifest['version']}", "",
             f"Created: {manifest['created_at']}  ",
             f"Code commit: `{manifest['code_commit']}`  ",
             f"CWE catalog: {manifest['cwe_catalog']['version']} ({manifest['cwe_catalog']['date']})", ""]
    if dev:
        lines += ["> **DEVELOPMENT RELEASE.** Contains sources whose license is not yet cleared. "
                  "Do not use for a model that will be shipped or published.", ""]
    lines += ["## Purpose",
              "Training and evaluating a small language model for source code vulnerability detection, "
              "CWE classification and vulnerable-line localization.", "",
              "## Files", "", "| File | Records | Vulnerable | sha256 |", "|---|---|---|---|"]
    for name, f in manifest["files"].items():
        lines.append(f"| {name} | {f['records']:,} | {f['vulnerable']:,} | `{f['sha256'][:16]}…` |")
    lines += ["", "## Sources", "", "| Source | License status | Version |", "|---|---|---|"]
    for s, info in manifest["sources"].items():
        lines.append(f"| {s} | {info['license_status']} | {'; '.join(info['versions'])} |")
    if manifest["excluded_sources"]:
        lines += ["", "Excluded: " + ", ".join(f"{s} ({st})" for s, st in manifest["excluded_sources"].items())]
    lines += ["", "## How it was built",
              "1. Each source converted to one schema (comments and label hints removed from Juliet/OWASP).",
              "2. Cleaning: length limits; CWE labels kept only for current, non-deprecated weaknesses.",
              "3. Exact duplicates removed; code labelled both vulnerable and safe removed.",
              "4. Records linked by CVE, commit, Juliet test case and near-duplicate similarity; "
              "each linked group placed entirely in one split.",
              "", "## Known limitations",
              "- Big-Vul, DiverseVul and Devign label a function vulnerable because a fix commit touched it; "
              "some of these labels are wrong.",
              "- Juliet and OWASP Benchmark are synthetic and much more regular than real code.",
              "- Most real-world data is C/C++; Java comes mostly from synthetic sources.",
              "- Flaw lines exist only for Big-Vul (from fix diffs) and Juliet (from FLAW comments); "
              "fixes that only add lines have no flaw lines.",
              "- Detailed counts: reports/cleaning_report.md and reports/dataset_report.md."]
    (out_dir / "DATACARD.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
