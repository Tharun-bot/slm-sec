"""Download every enabled dataset in config/sources.yaml into data/raw/<name>/.

Examples:
  python scripts/download_data.py --list
  python scripts/download_data.py --only bigvul devign
  python scripts/download_data.py               # everything enabled
"""
import argparse
import sys

from secslm.common.config import get_path
from secslm.common.logging_utils import get_logger
from secslm.common.paths import ensure_dirs
from secslm.data.download import download_file, resolve, verify
from secslm.data.manifest import already_have, load_manifest, record_file, safe_extract_zip, save_manifest
from secslm.data.sources import load_sources

log = get_logger("download_data")


def process_source(src: dict, manifest: dict) -> None:
    name = src["name"]
    out_dir = get_path("raw_dir") / name
    log.info("== %s (%s) ==", name, src["kind"])

    specs = resolve(src)
    log.info("%s: %d file(s) to fetch", name, len(specs))

    for spec in specs:
        local = out_dir / spec.rel_path
        if already_have(manifest, name, spec.rel_path, local, spec.sha256):
            log.info("%s: %s already downloaded, skipping", name, spec.rel_path)
            continue

        download_file(spec, local)
        try:
            sha256, md5 = verify(local, spec)
        except ValueError:
            bad = local.with_name(local.name + ".corrupt")
            local.replace(bad)
            log.error("%s: checksum failed, moved file to %s", name, bad.name)
            raise

        extracted_to = None
        if src.get("extract") and local.suffix == ".zip":
            target = out_dir / "extracted"
            n = safe_extract_zip(local, target)
            extracted_to = str(target.relative_to(get_path("raw_dir")))
            log.info("%s: extracted %d entries into %s", name, n, extracted_to)

        record_file(manifest, src, spec.rel_path, spec.url, spec.resolved_ref,
                    local.stat().st_size, sha256, md5, extracted_to)
        save_manifest(manifest)  # save after every file so progress survives a crash
        log.info("%s: %s OK sha256=%s", name, spec.rel_path, sha256[:16])

        if src["kind"] == "url" and not src.get("sha256"):
            log.warning("%s: no pinned sha256 in sources.yaml. Pin this value: %s", name, sha256)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", nargs="+", help="source names to download")
    parser.add_argument("--list", action="store_true", help="list sources and exit")
    args = parser.parse_args()

    ensure_dirs()
    sources = load_sources()

    if args.list:
        for s in sources:
            print(f"{s['name']:<18} {s['kind']:<12} license_status={s['license_status']}")
        return 0

    if args.only:
        known = {s["name"] for s in sources}
        unknown = set(args.only) - known
        if unknown:
            log.error("Unknown or disabled source(s): %s", ", ".join(sorted(unknown)))
            return 1
        sources = [s for s in sources if s["name"] in args.only]

    manifest = load_manifest()
    failed = []
    for src in sources:
        try:
            process_source(src, manifest)
        except Exception as e:  # one broken source must not stop the others
            log.error("%s FAILED: %s", src["name"], e)
            failed.append(src["name"])

    if failed:
        log.error("Finished with failures: %s", ", ".join(failed))
        return 1
    log.info("All sources downloaded and verified.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
