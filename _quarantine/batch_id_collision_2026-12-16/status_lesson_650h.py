#!/usr/bin/env python3
"""Status of Hassan's new 650 list (batch 650h) against the local OKTIMAS state.

Answers four questions per row, with evidence, never guessing:

    1. was the row's URL verified on GitHub?    empire_batch_650h_url_check.json
    2. is the slug already in the manifest?     brain/data/empire_specs.json (any list)
    3. does a native module already exist?      brain/empire_<slug_id>_integration.py
    4. is the upstream cloned anywhere?         owner__repo dirs in the known roots

The "already integrated" rows are reported, not re-added: the manifest owns one
row per repo and the seeder skips a slug the manifest already has.

    python scripts/status_lesson_650h.py
    python scripts/status_lesson_650h.py --json-out brain/data/x.json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

LIST_FILE = ROOT / "brain" / "data" / "empire_user_list_650h.txt"
CHECK_FILE = ROOT / "brain" / "data" / "empire_batch_650h_url_check.json"
SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
ALIAS_FILE = ROOT / "brain" / "data" / "empire_batch_650h_aliases.json"

WORKSPACE_ROOTS = [ROOT / "repos", ROOT / "external_clones"]
CLONE_ROOTS = [
    Path(r"C:\OKTIMAS_REPOS_650D"),
    Path(r"C:\OKTIMAS_REPOS_650D_SRC"),
    Path(r"C:\OKTIMAS_REPOS_948"),
    Path(r"C:\OKTIMAS_REPOS_TREELESS"),
    Path(r"C:\OKTIMAS_REPOS_650G"),
    Path(r"D:\OKTIMAS_REPOS"),
    Path(r"D:\OKTIMAS_REPOS_650E"),
    Path(r"F:\OKTIMAS_REPOS"),
    Path(r"F:\OKTIMAS_REPOS_650B"),
    Path(r"F:\AGENT_REPOS"),
]


def rows() -> list:
    out = []
    for line in LIST_FILE.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split("|")
        out.append({"num": int(parts[0]), "slug": parts[1].strip(),
                    "flag": parts[2].strip() if len(parts) > 2 else ""})
    return out


def slug_id(slug: str) -> str:
    ident = re.sub(r"[^a-z0-9]+", "_", slug.lower()).strip("_")[:60]
    if not ident or ident[0].isdigit():
        ident = "r" + ident
    return ident


def clones() -> set:
    found = set()
    for root in WORKSPACE_ROOTS + CLONE_ROOTS:
        if not root.exists():
            continue
        try:
            for child in root.iterdir():
                if child.is_dir() and not child.name.startswith("."):
                    found.add(child.name.lower())
        except OSError:
            continue
    return found


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--aliases", default=str(ALIAS_FILE))
    ap.add_argument("--json-out", default=str(ROOT / "brain" / "data" / "empire_batch_650h_status.json"))
    args = ap.parse_args()

    check = json.loads(CHECK_FILE.read_text(encoding="utf-8"))["rows"] if CHECK_FILE.exists() else {}
    aliases = {}
    apath = Path(args.aliases)
    if apath.exists():
        aliases = json.loads(apath.read_text(encoding="utf-8")).get("rows", {})

    specs = json.loads(SPECS_FILE.read_text(encoding="utf-8"))
    by_slug: dict = {}
    for spec in specs:
        s = str(spec.get("slug", "")).lower()
        if s:
            by_slug.setdefault(s, []).append(str(spec.get("list_id", "")))

    have_clone = clones()
    out = []
    for row in rows():
        num, slug = str(row["num"]), row["slug"]
        verdict = check.get(num, {}).get("status", "unknown")
        direct = verdict == "ok"
        alias = aliases.get(num, {})
        canonical = alias.get("full_name") if alias.get("status") == "alias" else (slug if direct else "")
        ident = slug_id(canonical or slug)
        module = (ROOT / "brain" / ("empire_%s_integration.py" % ident)).exists()
        prior = by_slug.get((canonical or slug).lower(), [])
        clone_keys = {
            (canonical or slug).replace("/", "__").lower(),
            slug.replace("/", "__").lower(),
        }
        out.append({
            "num": row["num"], "slug": slug, "flag": row["flag"],
            "verdict": verdict, "direct": direct,
            "alias": alias.get("status", "unknown"),
            "canonical": canonical, "resolution": alias.get("method", ""),
            "module": module, "manifest_lists": sorted(set(prior)),
            "cloned": any(k in have_clone for k in clone_keys),
        })

    counts = {
        "rows": len(out),
        "verified_ok": sum(r["direct"] for r in out),
        "alias": sum(1 for r in out if r["alias"] == "alias"),
        "none": sum(1 for r in out if r["alias"] == "none"),
        "unknown": sum(1 for r in out if r["verdict"] == "unknown" and r["alias"] == "unknown"),
        "module_present": sum(r["module"] for r in out),
        "in_manifest": sum(1 for r in out if r["manifest_lists"]),
        "cloned": sum(r["cloned"] for r in out),
    }
    counts["new_to_programme"] = sum(
        1 for r in out if r["canonical"] and not r["manifest_lists"])
    Path(args.json_out).write_text(
        json.dumps({"counts": counts, "rows": out}, indent=1, ensure_ascii=False),
        encoding="utf-8")
    print(json.dumps(counts, indent=1))

    new = [r for r in out if r["canonical"] and not r["manifest_lists"]]
    print("rows with a verified upstream that the programme does NOT own yet: %d" % len(new))
    for r in new[:25]:
        print("  #%d %s -> %s (%s)" % (r["num"], r["slug"], r["canonical"], r["resolution"]))
    unknown = [r for r in out if r["verdict"] == "unknown"]
    print("rows not URL-verified yet: %d" % len(unknown))
    return 0


if __name__ == "__main__":
    sys.exit(main())
