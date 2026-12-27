#!/usr/bin/env python3
"""Status of Hassan's eleventh list (650v11) against the local OKTIMAS state.

Answers three questions per row, with evidence, never guessing:

    1. does a native module already exist?      brain/empire_<slug_id>_integration.py
    2. is the slug already in the manifest?     brain/data/empire_specs.json (any list)
    3. is the upstream cloned anywhere?         owner__repo dirs in the known roots

Also reports which manifest list the slug already belongs to (so the same repo
is never integrated twice) and how many rows are still unknown.

    python scripts/status_lesson_650v11.py [--aliases brain/data/empire_batch_650v11_aliases.json]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

LIST_FILE = ROOT / "brain" / "data" / "empire_user_list_650v11.txt"
CHECK_FILE = ROOT / "brain" / "data" / "empire_batch_650v11_url_check.json"
SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
ALIAS_FILE = ROOT / "brain" / "data" / "empire_batch_650v11_aliases.json"
CLONE_ROOTS = [
    Path(r"C:\OKTIMAS_REPOS_650D"),
    Path(r"C:\OKTIMAS_REPOS_650D_SRC"),
    Path(r"C:\OKTIMAS_REPOS_948"),
    Path(r"C:\OKTIMAS_REPOS_TREELESS"),
    Path(r"C:\OKTIMAS_REPOS_650G"),
    Path(r"F:\OKTIMAS_REPOS"),
    Path(r"F:\OKTIMAS_REPOS_650B"),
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
    import re
    ident = re.sub(r"[^a-z0-9]+", "_", slug.lower()).strip("_")[:60]
    if not ident or ident[0].isdigit():
        ident = "r" + ident
    return ident


def clones() -> set:
    found = set()
    for root in CLONE_ROOTS:
        if not root.exists():
            continue
        try:
            for child in root.iterdir():
                if child.is_dir() and "__" in child.name:
                    found.add(child.name.lower())
        except OSError:
            continue
    return found


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--aliases", default=str(ALIAS_FILE))
    ap.add_argument("--json-out", default=str(ROOT / "brain" / "data" / "empire_batch_650v11_status.json"))
    args = ap.parse_args()

    check = json.loads(CHECK_FILE.read_text(encoding="utf-8"))["rows"] if CHECK_FILE.exists() else {}
    aliases = {}
    apath = Path(args.aliases)
    if apath.exists():
        aliases = json.loads(apath.read_text(encoding="utf-8")).get("rows", {})

    specs = json.loads(SPECS_FILE.read_text(encoding="utf-8"))
    by_slug = {}
    for spec in specs:
        s = str(spec.get("slug", "")).lower()
        if s:
            by_slug.setdefault(s, []).append(str(spec.get("list_id", "")))

    have_clone = clones()
    out = []
    for row in rows():
        num, slug = str(row["num"]), row["slug"]
        direct = check.get(num, {}).get("status") == "ok"
        alias = aliases.get(num, {})
        canonical = alias.get("full_name") if alias.get("status") == "alias" else (slug if direct else "")
        ident = slug_id(canonical or slug)
        try:
            from brain import empire_factory as _ef
            module = _ef.adapter_available(ident, str(ROOT / "brain"))
        except Exception:
            module = (ROOT / "brain" / ("empire_%s_integration.py" % ident)).exists()
        prior = by_slug.get((canonical or slug).lower(), [])
        clone_key = (canonical or slug).replace("/", "__").lower()
        out.append({
            "num": row["num"], "slug": slug, "flag": row["flag"],
            "direct": direct, "alias": alias.get("status", "unknown"),
            "canonical": canonical, "resolution": alias.get("method", ""),
            "module": module, "manifest_lists": sorted(set(prior)),
            "cloned": clone_key in have_clone,
        })

    counts = {
        "rows": len(out),
        "direct": sum(r["direct"] for r in out),
        "alias": sum(1 for r in out if r["alias"] == "alias"),
        "none": sum(1 for r in out if r["alias"] == "none"),
        "unknown": sum(1 for r in out if r["alias"] == "unknown"),
        "module": sum(r["module"] for r in out),
        "in_manifest": sum(1 for r in out if r["manifest_lists"]),
        "cloned": sum(r["cloned"] for r in out),
    }
    Path(args.json_out).write_text(
        json.dumps({"counts": counts, "rows": out}, indent=1, ensure_ascii=False),
        encoding="utf-8")
    print(json.dumps(counts, indent=1))
    new = [r for r in out if not r["module"] and r["canonical"]]
    print("new rows with a verified upstream and no module: %d" % len(new))
    for r in new[:20]:
        print("  #%d %s -> %s (%s)" % (r["num"], r["slug"], r["canonical"], r["resolution"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
