#!/usr/bin/env python3
"""Rebuild the 650e row → upstream resolution deterministically (strict pass).

Why: `brain/user_batch_650e.py` must be able to say, per row, which verified
upstream repo (if any) it maps to.  The old alias file contains pre-strict
guesses that point at `*/demo*` example repos, and the strict mapping that
produced the 383 pinned repos was never written back to disk.

This script writes that mapping down, using only verified evidence:

* target set  = `brain/data/empire_batch_650e_heads.json` (383 repos whose HEAD
  was really resolved on GitHub);
* a row maps to a target only when the normalised repo names are **identical**
  (lowercase, `demo` / `example(s)` / `sample` / `starter` tokens removed) and
  exactly one target matches.  Ambiguity → no map.  No fuzzy scoring, no guessing.
* rows already verified as written (`empire_batch_650e_url_check.json` status ok)
  keep their own slug.

    python scripts/resolve_lesson_650e_strict.py --check
    python scripts/resolve_lesson_650e_strict.py
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIST_FILE = ROOT / "brain" / "data" / "empire_user_list_650e.txt"
CHECK_FILE = ROOT / "brain" / "data" / "empire_batch_650e_url_check.json"
HEADS_FILE = ROOT / "brain" / "data" / "empire_batch_650e_heads.json"
OUT_FILE = ROOT / "brain" / "data" / "empire_batch_650e_resolution.json"

NOISE = re.compile(r"^(demo|example|examples|sample|samples|starter|quickstart)$")
SPLIT = re.compile(r"[^a-z0-9]+")


def norm_names(name: str) -> tuple[str, ...]:
    """Normalise a repo name: lowercase tokens, noise tokens dropped."""
    tokens = [t for t in SPLIT.split(name.lower()) if t]
    return tuple(t for t in tokens if not NOISE.match(t)) or tuple(tokens)


def exact_name(slug: str) -> str:
    return slug.partition("/")[2].lower()


def listed_rows() -> list[tuple[int, str]]:
    out = []
    for line in LIST_FILE.read_text(encoding="utf-8-sig", errors="replace").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = re.split(r"\t+|\|", line)
        if len(parts) < 2 or "/" not in parts[1]:
            continue
        out.append((int(parts[0].strip()), parts[1].strip()))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    checks = {int(k): v for k, v in
              json.loads(CHECK_FILE.read_text(encoding="utf-8"))["rows"].items()}
    heads = json.loads(HEADS_FILE.read_text(encoding="utf-8")).get("heads") or {}
    by_norm: dict[tuple[str, ...], list[str]] = {}
    by_name: dict[str, list[str]] = {}
    for slug in heads:
        by_name.setdefault(exact_name(slug), []).append(slug)
        norm = norm_names(exact_name(slug))
        if len(norm) >= 2:          # a single leftover token is not evidence
            by_norm.setdefault(norm, []).append(slug)

    resolution: dict[str, dict] = {}
    direct = alias = none = ambiguous = 0
    for num, listed in listed_rows():
        chk = checks.get(num) or {}
        if str(chk.get("status")) == "ok":
            slug = str(chk.get("full_name") or listed)
            resolution[str(num)] = {"listed": listed, "slug": slug, "how": "direct",
                                    "method": "exact", "license": chk.get("license") or "",
                                    "size_kb": int(chk.get("size_kb") or 0)}
            direct += 1
            continue
        owner, _, repo = listed.partition("/")
        # 1) exact repo-name match **and** same owner (a rename inside one org).
        #    Cross-owner name matches are rejected: "docs", "demo-movies" and
        #    friends belong to dozens of orgs, so name equality is not evidence.
        same_name = [c for c in by_name.get(repo.lower(), [])
                     if c.split("/", 1)[0].lower() == owner.lower()]
        if len(same_name) == 1:
            resolution[str(num)] = {"listed": listed, "slug": same_name[0], "how": "alias",
                                    "method": "exact-name-same-owner"}
            alias += 1
            continue
        # 2) noise-stripped match, only with >=2 meaningful tokens left
        norm = norm_names(repo)
        cands = by_norm.get(norm, []) if len(norm) >= 2 else []
        if len(cands) > 1:
            same = [c for c in cands if c.split("/", 1)[0].lower() == owner.lower()]
            if len(same) == 1:
                cands = same
            else:
                resolution[str(num)] = {
                    "listed": listed, "slug": "", "how": "none",
                    "method": "ambiguous",
                    "candidates": sorted(cands)[:5],
                    "reason": "several verified repos share this name"}
                ambiguous += 1
                continue
        if len(cands) == 1:
            resolution[str(num)] = {"listed": listed, "slug": cands[0], "how": "alias",
                                    "method": "strict-name-match"}
            alias += 1
        else:
            resolution[str(num)] = {"listed": listed, "slug": "", "how": "none",
                                    "method": "no-match",
                                    "reason": "404 on GitHub and no verified repo with this name"}
            none += 1

    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "list": "650e",
        "rule": ("target set = pinned HEADs; match only when the normalised repo name "
                 "is identical (demo/example/sample tokens removed) and unique"),
        "counts": {"direct": direct, "alias": alias, "none": none, "ambiguous": ambiguous,
                   "rows": len(resolution)},
        "rows": {k: resolution[k] for k in sorted(resolution, key=int)},
    }
    text = json.dumps(payload, indent=1, ensure_ascii=False)
    current = OUT_FILE.read_text(encoding="utf-8") if OUT_FILE.exists() else ""
    print("direct %d | alias %d | none %d (ambiguous %d)"
          % (direct, alias, none, ambiguous))
    if args.check:
        print("up to date" if current == text else "STALE")
        return 0 if current == text else 1
    OUT_FILE.write_text(text, encoding="utf-8")
    print("wrote", OUT_FILE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
