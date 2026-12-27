# -*- coding: utf-8 -*-
"""Honest coverage audit: Hassan ki 1000-repo list vs OKTIMAS registry.

Reads
  docs/repo_queue_parts/user_list_1000_2026-12-16.txt   (requested slugs)
  brain/data/repo_cards.json                            (verified cards)
  docs/oktimas_repo_queue.json                          (statuses + aliases)

Writes (evidence only, no guessing)
  docs/USER_LIST_1000_AUDIT_2026-12-16.md
  docs/repo_queue_parts/worklist_user_1000_missing_2026-12-16.txt
  docs/repo_queue_parts/worklist_user_1000_metadata_only_2026-12-16.txt

Usage
  python scripts/audit_user_list_1000.py
  python scripts/audit_user_list_1000.py --json
"""
import argparse
import json
import os
import sys
import time
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

LIST = os.path.join(ROOT, "docs", "repo_queue_parts",
                    "user_list_1000_2026-12-16.txt")
CARDS = os.path.join(ROOT, "brain", "data", "repo_cards.json")
QUEUE = os.path.join(ROOT, "docs", "oktimas_repo_queue.json")

OUT_MD = os.path.join(ROOT, "docs", "USER_LIST_1000_AUDIT_2026-12-16.md")
OUT_MISSING = os.path.join(ROOT, "docs", "repo_queue_parts",
                           "worklist_user_1000_missing_2026-12-16.txt")
OUT_META = os.path.join(ROOT, "docs", "repo_queue_parts",
                        "worklist_user_1000_metadata_only_2026-12-16.txt")


def load_json(path, default):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except Exception as exc:  # noqa: BLE001
        print("WARN cannot read %s: %s" % (path, exc))
        return default


def read_list(path):
    out = []
    seen = set()
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            s = line.strip()
            if not s or s.startswith("#"):
                continue
            if "/" not in s:
                continue
            k = s.lower()
            if k in seen:
                continue
            seen.add(k)
            out.append(s)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true", help="machine-readable only")
    args = ap.parse_args()

    requested = read_list(LIST)
    cards = load_json(CARDS, {})
    queue = load_json(QUEUE, [])

    # card keys are lowercase slugs; keep the raw key for reporting
    card_by_key = {}
    for key, facts in cards.items():
        card_by_key[str(key).lower()] = facts

    # queue index: many aliases point at the same canonical repo
    q_index = {}
    for row in queue:
        if not isinstance(row, dict):
            continue
        for field in ("canonical_repo", "repo", "key"):
            val = row.get(field)
            if isinstance(val, str) and val:
                q_index.setdefault(val.lower(), row)

    buckets = {"cloned": [], "metadata": [], "unavailable": [], "missing": []}
    detail = []

    for slug in requested:
        key = slug.lower()
        facts = card_by_key.get(key)
        qrow = q_index.get(key)
        # follow the queue alias if the requested slug is an old name
        canonical = key
        if qrow:
            canon = qrow.get("canonical_repo") or qrow.get("repo")
            if isinstance(canon, str) and canon:
                canonical = canon.lower()
                if facts is None:
                    facts = card_by_key.get(canonical)

        if facts is None:
            status = "MISSING_CARD"
            bucket = "missing"
        elif facts.get("unavailable"):
            status = "UNAVAILABLE_UPSTREAM"
            bucket = "unavailable"
        elif facts.get("present"):
            status = "CLONED_PRESENT"
            bucket = "cloned"
        elif facts.get("metadata_only"):
            status = "METADATA_ONLY"
            bucket = "metadata"
        else:
            status = "CARD_NO_SOURCE"
            bucket = "missing"

        qstatus = (qrow or {}).get("status") or "-"
        licence = ((facts or {}).get("license") or {}).get("spdx") or "-"
        buckets[bucket].append(slug)
        detail.append({"slug": slug, "canonical": canonical, "status": status,
                       "queue_status": qstatus, "license": licence,
                       "clone_path": (facts or {}).get("clone_path") or ""})

    total = len(requested)
    covered = len(buckets["cloned"]) + len(buckets["metadata"])

    if args.json:
        print(json.dumps({"total": total, "covered": covered,
                          "buckets": {k: len(v) for k, v in buckets.items()},
                          "detail": detail}, ensure_ascii=False, indent=1))
        return 0

    # ---- worklists -------------------------------------------------------
    with open(OUT_MISSING, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("# 1000-list: NO verified card at all (%d)\n"
                 % len(buckets["missing"]))
        fh.write("# source: docs/USER_LIST_1000_AUDIT_2026-12-16.md\n")
        for slug in buckets["missing"]:
            fh.write(slug + "\n")

    with open(OUT_META, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("# 1000-list: metadata-only, full clone still wanted (%d)\n"
                 % len(buckets["metadata"]))
        fh.write("# source: docs/USER_LIST_1000_AUDIT_2026-12-16.md\n")
        for slug in buckets["metadata"]:
            fh.write(slug + "\n")

    # ---- report ----------------------------------------------------------
    lic_counts = Counter(d["license"] for d in detail if d["status"] != "MISSING_CARD")
    q_counts = Counter(d["queue_status"] for d in detail)
    pct = (covered * 100.0 / total) if total else 0.0

    lines = []
    A = lines.append
    A("# USER LIST 1000 — COVERAGE AUDIT")
    A("")
    A("Generated: %s by `scripts/audit_user_list_1000.py`" %
      time.strftime("%Y-%m-%d %H:%M:%S%z"))
    A("")
    A("Requested slugs: **%d** (unique)" % total)
    A("")
    A("| Bucket | count | share |")
    A("|---|---|---|")
    for name, label in (("cloned", "Full clone present + card"),
                        ("metadata", "Metadata-only card (license/manifests/README fetched)"),
                        ("unavailable", "Upstream unreachable (honest 404 card)"),
                        ("missing", "NO card at all — must integrate")):
        c = len(buckets[name])
        A("| %s | %d | %.1f%% |" % (label, c, (c * 100.0 / total) if total else 0))
    A("")
    A("**Verified coverage (clone + metadata): %d/%d = %.1f%%**" %
      (covered, total, pct))
    A("")
    A("## Queue statuses seen for these repos")
    A("")
    A("| status | count |")
    A("|---|---|")
    for k, v in q_counts.most_common():
        A("| `%s` | %d |" % (k, v))
    A("")
    A("## Licence spread (cards that exist)")
    A("")
    A("| spdx | count |")
    A("|---|---|")
    for k, v in lic_counts.most_common(20):
        A("| %s | %d |" % (k, v))
    A("")
    A("## Needing integration (%d)" % len(buckets["missing"]))
    A("")
    for slug in buckets["missing"]:
        A("- `%s`" % slug)
    A("")
    A("## Worklists")
    A("")
    A("- missing -> `docs/repo_queue_parts/worklist_user_1000_missing_2026-12-16.txt`")
    A("- metadata-only -> `docs/repo_queue_parts/worklist_user_1000_metadata_only_2026-12-16.txt`")

    with open(OUT_MD, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")

    print("requested=%d  cloned=%d  metadata=%d  unavailable=%d  missing=%d"
          % (total, len(buckets["cloned"]), len(buckets["metadata"]),
             len(buckets["unavailable"]), len(buckets["missing"])))
    print("covered=%d/%d = %.1f%%" % (covered, total, pct))
    print("report -> %s" % OUT_MD)
    print("missing worklist -> %s" % OUT_MISSING)
    return 0


if __name__ == "__main__":
    sys.exit(main())
