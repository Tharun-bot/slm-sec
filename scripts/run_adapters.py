"""Convert raw datasets into data/interim/adapters/<name>.jsonl.

  python scripts/run_adapters.py                 # all adapters
  python scripts/run_adapters.py --only devign   # just one
"""
import argparse
import json
import sys
import time

from secslm.common.config import get_path
from secslm.common.logging_utils import get_logger
from secslm.data.adapters import ADAPTERS
from secslm.data.adapters.common import write_adapter_output

log = get_logger("run_adapters")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", nargs="+", choices=sorted(ADAPTERS))
    args = parser.parse_args()

    names = args.only or sorted(ADAPTERS)
    all_stats, failed = {}, []
    for name in names:
        start = time.time()
        try:
            all_stats[name] = write_adapter_output(name, ADAPTERS[name]())
            all_stats[name]["seconds"] = round(time.time() - start, 1)
        except Exception as e:
            log.error("%s FAILED: %s", name, e)
            failed.append(name)

    stats_path = get_path("adapters_dir") / "adapter_stats.json"
    old = json.loads(stats_path.read_text()) if stats_path.exists() else {}
    old.update(all_stats)
    stats_path.write_text(json.dumps(old, indent=2, sort_keys=True))
    log.info("Stats written to %s", stats_path)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
