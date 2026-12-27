# -*- coding: utf-8 -*-
"""Verify licences for the rows that still lack evidence (resumable, fast).

Design (2026-12-10 incident ke baad)
    * dead links (404) skip — un ka licence hota hi nahi
    * jinke paas evidence pehle se hai, unhe dobara nahi poochte
    * har repo ke liye max 6 requests (LICENSE/COPYING main, phir master)
    * result **journal** me turant append hota hai: process mar jaye to kaam
      zaya nahi, dobara chalane par resume hota hai
    * audit file sirf aakhir me, atomic replace se update hoti hai

Usage:
  python scripts/verify_missing_licences.py --dry-run
  python scripts/verify_missing_licences.py
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)

from brain.license_detect import classify, evidence  # noqa: E402

AUDIT = os.path.join(ROOT, "brain", "data", "batch14_license_check.jsonl")
LINKS = os.path.join(ROOT, "docs", "repo14_links_2026-12-10.json")
JOURNAL = os.path.join(ROOT, "docs", "b14_licence_journal_2026-12-10.jsonl")
FILES = ["LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING", "LICENCE"]
BRANCHES = ["main", "master"]
# 5 files × 2 branches = 10; pehle 6 tha jis se master branch ka LICENSE.txt
# kabhi try hi nahi hota tha (redmine jaisi repos ghalti se "no_license_file"
# ban gayi thin).
MAX_REQUESTS = 10
BACKUPS = [
    os.path.join(ROOT, "brain", "data", "batch14_license_check.before_full_verify.jsonl"),
    os.path.join(ROOT, "brain", "data", "batch14_license_check.v1_naive.jsonl"),
]


def has_evidence(rec):
    return bool(rec.get("evidence")) and rec.get("spdx") not in (
        "", None, "unrecognised", "no_license_file")


def merge_keep_evidence(base, fresh):
    """Fresh check evidence-less ho aur purane me proof ho -> purana rakho."""
    if has_evidence(fresh):
        return fresh
    if has_evidence(base):
        return base
    return fresh


def get(url, timeout=15):
    import urllib.error
    import urllib.request
    req = urllib.request.Request(url, headers={"User-Agent": "OKTIMAS/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read(14000).decode("utf-8", "replace")
    except urllib.error.HTTPError:
        return None
    except Exception:  # noqa: BLE001
        return None


def load_jsonl(path):
    out = {}
    if not os.path.exists(path):
        return out
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except Exception:  # noqa: BLE001
                continue
            if rec.get("num"):
                out[rec["num"]] = rec
    return out


def probe(path):
    """Return {file, spdx, evidence} — max MAX_REQUESTS network calls."""
    used = 0
    for branch in BRANCHES:
        for name in FILES:
            if used >= MAX_REQUESTS:
                return {"file": "", "spdx": "", "evidence": ""}
            used += 1
            text = get("https://raw.githubusercontent.com/%s/%s/%s"
                       % (path, branch, name))
            if text and len(text) > 60:
                spdx = classify(text)
                return {"file": name + "@" + branch, "spdx": spdx,
                        "evidence": evidence(text)}
    return {"file": "", "spdx": "", "evidence": ""}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--repair-only", action="store_true",
                    help="network nahi; sirf journal+backups se audit merge/repair")
    ap.add_argument("--nums", default="",
                    help="comma-separated row numbers: sirf ye dobara check karo")
    args = ap.parse_args()

    audit = load_jsonl(AUDIT)
    journal = load_jsonl(JOURNAL)
    dead = set()
    if os.path.exists(LINKS):
        with open(LINKS, encoding="utf-8") as fh:
            for rec in json.load(fh):
                if rec.get("status") == 404:
                    dead.add(rec.get("num"))

    todo = []
    for num, rec in sorted(audit.items()):
        if num in journal:
            continue
        if num in dead:
            continue
        if rec.get("evidence") and rec.get("spdx") not in ("", "unrecognised",
                                                           "no_license_file"):
            continue
        todo.append((num, rec.get("path", "")))
    if args.limit:
        todo = todo[: args.limit]
    if args.nums:
        wanted = [int(x) for x in args.nums.split(",") if x.strip().isdigit()]
        todo = [(num, audit[num].get("path", "")) for num in wanted if num in audit]
    if args.repair_only:
        todo = []
    print("audit=%d journal=%d dead=%d todo=%d"
          % (len(audit), len(journal), len(dead), len(todo)), flush=True)
    if args.dry_run:
        for num, path in todo[:30]:
            print("  %3d %s" % (num, path))
        return 0

    with open(JOURNAL, "a", encoding="utf-8") as jh:
        for i, (num, path) in enumerate(todo, 1):
            got = probe(path)
            rec = {"num": num, "path": path, "file": got["file"],
                   "spdx": got["spdx"] or ("no_license_file" if not got["file"]
                                           else "unrecognised"),
                   "evidence": got["evidence"],
                   "checked_at": __import__("time").strftime("%Y-%m-%dT%H:%M:%S%z")}
            jh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            jh.flush()
            if i % 20 == 0 or i == len(todo):
                print("[%d/%d] %-45s %s" % (i, len(todo), path, rec["spdx"]),
                      flush=True)

    # merge journal into audit (atomic). Evidence wale record ko evidence-less
    # fresh result se downgrade nahi karte.
    merged = dict(audit)
    backups = {}
    for path in BACKUPS:
        for num, rec in load_jsonl(path).items():
            if has_evidence(rec) and not has_evidence(backups.get(num) or {}):
                backups[num] = rec
    for num, rec in load_jsonl(JOURNAL).items():
        base = dict(merged.get(num) or {})
        pick = merge_keep_evidence(base, {k: v for k, v in rec.items() if v})
        base.update(pick)
        merged[num] = base
    repaired = 0
    for num, rec in backups.items():
        cur = merged.get(num) or {}
        if not has_evidence(cur) and num not in dead:
            merged[num] = {**cur, **rec}
            repaired += 1

    # Manual, evidence-backed overrides (custom licences jo classifier nahi
    # pehchanta). Har entry me file + evidence + source lazmi hai.
    overrides_path = os.path.join(ROOT, "brain", "data", "licence_overrides.json")
    applied = 0
    if os.path.exists(overrides_path):
        with open(overrides_path, encoding="utf-8") as fh:
            overrides = json.load(fh)
        for key, rec in overrides.items():
            try:
                num = int(key)
            except (TypeError, ValueError):
                continue
            base = dict(merged.get(num) or {})
            base.update(rec)
            merged[num] = base
            applied += 1
    tmp = AUDIT + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        for num in sorted(merged):
            fh.write(json.dumps(merged[num], ensure_ascii=False) + "\n")
    os.replace(tmp, AUDIT)
    verified = sum(1 for r in merged.values() if has_evidence(r))
    print("journal entries: %d | audit rows: %d | verified(with evidence): %d "
          "| evidence restored from backups: %d"
          % (len(load_jsonl(JOURNAL)), len(merged), verified, repaired))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
