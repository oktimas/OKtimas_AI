# -*- coding: utf-8 -*-
"""One honest progress snapshot across verification, cards and the queue."""
import json
import os
import time
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARDS = os.path.join(ROOT, "brain", "data", "repo_cards.json")
VERIFY = os.path.join(ROOT, "brain", "data", "repo_verify_all.json")
QUEUE = os.path.join(ROOT, "docs", "oktimas_repo_queue.json")
OUT = os.path.join(ROOT, "docs", "INTEGRATION_PROGRESS.md")


def load(path, default):
    try:
        return json.load(open(path, encoding="utf-8"))
    except Exception:
        return default


def main():
    cards = load(CARDS, {})
    verify = load(VERIFY, [])
    queue = load(QUEUE, [])

    cloned = [c for c in cards.values() if c.get("present")]
    meta = [c for c in cards.values() if c.get("metadata_only") and not c.get("present")]
    lic = Counter(((c.get("license") or {}).get("spdx") or "unknown") for c in cloned)
    meta_lic = Counter(((c.get("license") or {}).get("spdx") or "unknown") for c in meta)
    qstat = Counter(str(e.get("status")) for e in queue)
    total = len(verify)

    lines = ["# INTEGRATION PROGRESS — %s" % time.strftime("%Y-%m-%d %H:%M:%S"), ""]
    lines.append("## Cards (verified facts)")
    lines.append("")
    lines.append("| | |")
    lines.append("|---|---|")
    lines.append("| repos in union | %d |" % total)
    lines.append("| cards written | **%d** |" % len(cards))
    lines.append("| cloned + carded | %d |" % len(cloned))
    lines.append("| metadata-only cards (disk blocked) | %d |" % len(meta))
    lines.append("| no card yet | %d |" % (total - len(cards)))
    lines.append("")
    if lic:
        lines.append("Cloned licence mix: " + ", ".join(
            "%s %d" % (k, v) for k, v in lic.most_common(10)))
        lines.append("")
    if meta_lic:
        lines.append("Metadata licence mix: " + ", ".join(
            "%s %d" % (k, v) for k, v in meta_lic.most_common(10)))
        lines.append("")
    lines.append("## Queue status")
    lines.append("")
    lines.append("| status | rows |")
    lines.append("|---|---|")
    for k, v in qstat.most_common():
        lines.append("| %s | %d |" % (k, v))
    lines.append("")
    lines.append("## Disk")
    lines.append("")
    try:
        free = os.statvfs("D:\\").f_bavail * os.statvfs("D:\\").f_frsize / 1024 ** 3
    except AttributeError:
        import shutil
        free = shutil.disk_usage("D:\\").free / 1024 ** 3
    lines.append("D: free **%.2f GB**" % free)
    lines.append("")
    lines.append("Refresh: `python scripts/progress_report.py` · "
                 "`python scripts/verify_all_repos.py` · "
                 "`python scripts/build_cloned_worklist.py`")
    with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
