"""Build data/interim/cwe_catalog.json from MITRE's XML. Run: python scripts/build_cwe_catalog.py"""
import sys
from collections import Counter

from secslm.common.logging_utils import get_logger
from secslm.data.cwe_catalog import build_catalog, find_xml, save_catalog

log = get_logger("build_cwe_catalog")


def main() -> int:
    xml_path = find_xml()
    log.info("Parsing %s", xml_path.name)
    catalog = build_catalog(xml_path)
    path = save_catalog(catalog)

    entries = catalog["entries"]
    kinds = Counter(e["kind"] for e in entries.values())
    deprecated = sum(1 for e in entries.values() if e["status"] == "Deprecated")
    log.info("CWE version %s (%s): %d entries %s, %d deprecated -> %s",
             catalog["version"], catalog["date"], len(entries), dict(kinds), deprecated, path)

    for cwe in ("CWE-79", "CWE-89", "CWE-787"):  # quick sanity check on well-known entries
        e = entries.get(cwe)
        if e:
            log.info("  %s %s | parents=%s | %d mitigations", cwe, e["name"], e["parents"], len(e["mitigations"]))
        else:
            log.warning("  %s not found: the XML format may have changed", cwe)
    return 0


if __name__ == "__main__":
    sys.exit(main())
