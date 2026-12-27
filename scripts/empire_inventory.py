"""OKTIMAS Empire Repos — master inventory.

Hassan ka hukam (2026-12-09): saari di hui repos verify karo — kaunsi cloned,
kaunsi integrated, kaunsi missing — aur list banao. Ye script:

  1. Har repo-list file (txt/csv/json) parse karta hai, github slug (owner/repo)
     nikalta hai.
  2. Clone check: C: repos/ + repos/memory/ + D:/OKTIMAS_REPOS/ (case-insensitive).
  3. Integration check: brain/data/empire_specs.json ke slug set ke against.
  4. Teen lists output karta hai:
       - cloned+integrated  (skip)
       - cloned-not-integrated (adapter chahiye)
       - not-cloned (clone + integrate)
  5. Summary counts.

Usage:
    python scripts/empire_inventory.py [--out docs/empire_inventory]
"""
from __future__ import annotations

import csv
import io
import json
import os
import re
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUEUE = os.path.join(BASE, "docs", "repo_queue_parts")
SPECS = os.path.join(BASE, "brain", "data", "empire_specs.json")

CLONE_ROOTS = [
    os.path.join(BASE, "repos"),
    os.path.join(BASE, "repos", "memory"),
    r"D:\OKTIMAS_REPOS",
]

GH_RE = re.compile(r"github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)")
BARE_RE = re.compile(r"^([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)$")

# Files jo list nahi — status/diagnostics hain, parse nahi karte.
SKIP_FILES = {
    "MANIFEST.json", "MANIFEST.md", "PART_1_PROGRESS.md",
    "audit_cad690_cloned_2026-12-09.txt", "batch_911_clone_status_2026-12-07.txt",
    "batch_cad690_clone_status_2026-12-07.txt", "batch_911_summary_2026-12-07.txt",
    "batch_cad690_summary_2026-12-07.txt", "batch14_summary_2026-12-07.txt",
    "batch14_list_part1_2026-12-07.txt", "batch14_list_part2_2026-12-07.txt",
    "d911_cleanup_manifest_2026-12-07.txt", "d911_clone_sizes_2026-12-07.txt",
    "git_removal_manifest_2026-12-08.txt", "missing_clone_2026-12-08.txt",
    "missing_everything_2026-12-08.txt", "worklist_batch14.txt",
    "worklist_cloned_uncarded.txt", "worklist_no_module.txt",
    "batch_684_new_2026-12-07.txt",
}

# Explicitly parse hone wale source batch files.
SOURCE_FILES = [
    "batch_911_list_2026-12-07.txt",
    "batch_cad690_list_2026-12-07.txt",
    "batch14_list_2026-12-07.txt",
    "batch_684_list_2026-12-07.txt",
    "batch_user_1000_2026-12-08.csv",
    "batch_user_500_2026-12-09.csv",
    "b_201_350.csv", "b_351_500.csv", "b_501_650.csv",
    "b_651_800.csv", "b_801_900.csv",
    "PART_1.json", "PART_2.json", "PART_3.json",
    "PART_4.json", "PART_5.json", "PART_6.json",
]


def slug_key(owner: str, repo: str) -> str:
    return f"{owner.lower()}/{repo.lower()}"


def parse_txt(path: str, out: dict[str, str]):
    """3 format: `name: https://github.com/o/r`, `o/r`, `name (owner): url`."""
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            m = GH_RE.search(line)
            if m:
                out.setdefault(slug_key(m.group(1), m.group(2)), src(path))
            else:
                m = BARE_RE.match(line)
                if m and "/" in line:
                    out.setdefault(slug_key(m.group(1), m.group(2)), src(path))


def parse_csv(path: str, out: dict[str, str]):
    with open(path, encoding="utf-8", errors="replace", newline="") as fh:
        for row in csv.reader(fh):
            if not row or (row[0] or "").lstrip().startswith("#"):
                continue
            url = next((c for c in row if "github.com/" in c), "")
            m = GH_RE.search(url)
            if m:
                out.setdefault(slug_key(m.group(1), m.group(2)), src(path))


def parse_json(path: str, out: dict[str, str]):
    try:
        data = json.load(open(path, encoding="utf-8"))
    except Exception:
        return
    items = data if isinstance(data, list) else data.get("repos", data.get("items", []))
    if not isinstance(items, list):
        return
    for it in items:
        if isinstance(it, str):
            m = GH_RE.search(it)
            if m:
                out.setdefault(slug_key(m.group(1), m.group(2)), src(path))
        elif isinstance(it, dict):
            url = it.get("url") or it.get("html_url") or it.get("link") or ""
            m = GH_RE.search(str(url))
            if m:
                out.setdefault(slug_key(m.group(1), m.group(2)), src(path))


def src(path: str) -> str:
    return os.path.basename(path)


def load_integrated() -> set[str]:
    try:
        specs = json.load(open(SPECS, encoding="utf-8"))
    except Exception:
        return set()
    s = set()
    for it in specs:
        slug = it.get("slug")
        if slug and "/" in slug:
            s.add(slug.lower())
    return s


def scan_clones() -> dict[str, str]:
    """Har clone root ke dirs se slug map banao (org__repo -> org/repo)."""
    found: dict[str, str] = {}
    for root in CLONE_ROOTS:
        if not os.path.isdir(root):
            continue
        try:
            names = os.listdir(root)
        except OSError:
            continue
        for name in names:
            if "__" not in name:
                continue
            org, repo = name.split("__", 1)
            key = slug_key(org, repo)
            found.setdefault(key, os.path.join(root, name))
    return found


def main() -> int:
    all_slugs: dict[str, str] = {}
    for name in SOURCE_FILES:
        path = os.path.join(QUEUE, name)
        if not os.path.exists(path):
            print(f"!! missing source: {name}")
            continue
        if name.endswith(".csv"):
            parse_csv(path, all_slugs)
        elif name.endswith(".json"):
            parse_json(path, all_slugs)
        else:
            parse_txt(path, all_slugs)

    integrated = load_integrated()
    clones = scan_clones()

    # Empires jinka integration hai lekin source list mein nahi (report only).
    extra_integrated = integrated - set(all_slugs)

    done, need_adapter, need_clone = [], [], []
    for key in sorted(all_slugs):
        has_clone = key in clones
        has_int = key in integrated
        if has_clone and has_int:
            done.append(key)
        elif has_clone and not has_int:
            need_adapter.append(key)
        else:
            need_clone.append(key)

    print("=" * 64)
    print(f"Total unique slugs (all user lists): {len(all_slugs)}")
    print(f"  source files parsed: {len([f for f in SOURCE_FILES if os.path.exists(os.path.join(QUEUE,f))])}")
    print(f"  integrated styles: {len(integrated)} (specs)")
    print(f"  clones on disk (all roots): {len(clones)}")
    print("")
    print(f"  CLONED + INTEGRATED  (skip): {len(done)}")
    print(f"  CLONED, NO INTEGRATION      : {len(need_adapter)}")
    print(f"  NOT CLONED                  : {len(need_clone)}")
    print(f"  integrated but not in ANY user list: {len(extra_integrated)} "
          f"(anchor + purani waves)")
    print("=" * 64)

    out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else None
    if out:
        os.makedirs(out, exist_ok=True)
        for label, items in [("cloned_integrated", done),
                             ("cloned_no_adapter", need_adapter),
                             ("not_cloned", need_clone)]:
            with open(os.path.join(out, f"{label}.txt"), "w", encoding="utf-8") as fh:
                fh.write(f"# {label} — {len(items)} repos\n")
                for k in items:
                    srcs = all_slugs.get(k, "?")
                    fh.write(f"{k}\t{srcs}\n")
        with open(os.path.join(out, "summary.txt"), "w", encoding="utf-8") as fh:
            fh.write(f"total={len(all_slugs)} done={len(done)} "
                     f"adapter={len(need_adapter)} not_cloned={len(need_clone)}\n")
        print(f"\nLists saved under: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
