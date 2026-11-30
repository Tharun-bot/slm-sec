"""Group related records and assign every group to train / val / test.

  input : data/interim/clean.jsonl
  output: data/interim/splits.json   (sample_id -> split, group)
"""
import json
import sys
import time
from collections import Counter, defaultdict

from secslm.common.config import get_path
from secslm.common.logging_utils import get_logger
from secslm.data.grouping import NearDupFinder, UnionFind, link_keys, split_for_group
from secslm.data.quality import load_dataset_config

log = get_logger("split_dataset")


def main() -> int:
    cfg = load_dataset_config()
    nd, sp = cfg["neardup"], cfg["split"]
    interim = get_path("interim_dir")
    neardup_sources = set(nd["sources"])

    uf = UnionFind()
    finder = NearDupFinder(nd["threshold"], nd["num_perm"], nd["shingle_size"])
    ids, sources = [], {}
    links_joined = 0
    refused_pairs = []      # near-duplicate pairs we refused to join because of max_group_size
    start = time.time()

    with open(interim / "clean.jsonl", encoding="utf-8") as f:
        for n, line in enumerate(f, start=1):
            rec = json.loads(line)
            sid = rec["sample_id"]
            ids.append(sid)
            sources[sid] = rec["source_dataset"]
            uf.find(sid)
            # hard links (same CVE / commit / test case): always joined, no size limit
            for key in link_keys(rec):
                uf.union(sid, key)
            # soft links (near-duplicates): only for real-world sources, and size-limited
            if rec["source_dataset"] in neardup_sources:
                for other in finder.add(sid, rec["code"]):
                    if uf.union(sid, other, max_size=nd["max_group_size"]):
                        links_joined += 1
                    else:
                        refused_pairs.append((sid, other))
            if n % 50000 == 0:
                log.info("  %d records grouped (%.0fs)", n, time.time() - start)

    # name every group by its smallest member key, so names don't depend on processing order
    members = defaultdict(list)
    for key in list(uf.parent):
        members[uf.find(key)].append(key)
    group_name = {root: min(keys) for root, keys in members.items()}

    assignment = {}
    group_sizes = Counter()
    for sid in ids:
        g = group_name[uf.find(sid)]
        assignment[sid] = {"split": split_for_group(g, sp["seed"], sp["train"], sp["val"]), "group": g}
        group_sizes[g] += 1

    # leakage check: refused near-duplicate pairs that ended up in different splits
    crossing = sum(1 for a, b in refused_pairs if assignment[a]["split"] != assignment[b]["split"])

    out = interim / "splits.json"
    out.write_text(json.dumps(assignment), encoding="utf-8")

    per_split = Counter(a["split"] for a in assignment.values())
    per_source_split = defaultdict(Counter)
    for sid, a in assignment.items():
        per_source_split[sources[sid]][a["split"]] += 1

    log.info("Near-duplicate links joined: %d | refused by max_group_size: %d | of those across splits: %d",
             links_joined, len(refused_pairs), crossing)
    log.info("Groups: %d | records per split: %s", len(group_sizes), dict(per_split))
    for src, c in sorted(per_source_split.items()):
        total = sum(c.values())
        log.info("  %-16s train %.1f%% | val %.1f%% | test %.1f%%", src,
                 100 * c["train"] / total, 100 * c["val"] / total, 100 * c["test"] / total)
    log.info("Largest groups: %s", group_sizes.most_common(5))
    log.info("Wrote %s", out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
