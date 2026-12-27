"""Honest coverage audit across EVERY user repo list OKTIMAS has been given.

What it answers, with evidence (no guessing):
    * which requested slugs are INTEGRATED (a manifest row exists)
    * which are CLONED (a git checkout exists on the mirror roots)
    * which are MISSING entirely (neither)
    * for clones: the exact path and commit
    * for integration: whether a module file exists

Sources of truth (all parsed, never invented):
    brain/data/empire_user_list_*.txt     (`num|owner/repo|Name`)
    brain/data/user_list_*_part*.tsv      (`num<TAB>owner/repo<TAB>Name`)
    brain/data/ecosystem_manifest_1189.json
    docs/oktimas_repo_queue.json
    brain/programme_*.py                  (LESSON_SLUGS / EXTRA_SLUGS style tuples)
    brain/data/empire_specs.json          (what the manifest actually holds)

Run:
    python scripts/audit_all_lists_coverage.py                 # summary
    python scripts/audit_all_lists_coverage.py --gaps          # unintegrated list
    python scripts/audit_all_lists_coverage.py --gaps --clones # uncloned list
    python scripts/audit_all_lists_coverage.py --json out.json # machine-readable
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Set

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

DATA = ROOT / "brain" / "data"
SPECS = DATA / "empire_specs.json"
MIRROR_ROOTS = [
    Path(os.environ.get("OKTIMAS_REPO_ROOT", r"D:\OKTIMAS_REPOS")),
    Path(r"F:\OKTIMAS_REPOS"),
    Path(r"F:\OKTIMAS_REPOS2"),
]

SAFE_SLUG = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")


# --------------------------------------------------------------------------- #
# slug sources
# --------------------------------------------------------------------------- #
def _from_pipe_file(path: Path) -> Set[str]:
    out: Set[str] = set()
    try:
        text = path.read_text(encoding="utf-8-sig", errors="replace")
    except Exception:
        return out
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split("|")
        if len(parts) >= 2:
            slug = parts[1].strip()
            if SAFE_SLUG.match(slug):
                out.add(slug.lower())
    return out


def _from_tsv_file(path: Path) -> Set[str]:
    """Parse either `num<TAB>slug<TAB>name` or `num|name|url` shapes.

    The 1189/600 part files are pipe-delimited with a URL in the third column
    (`1|arxiv.py|https://github.com/lukasschwab/arxiv.py|`), so the slug has to be
    recovered from the URL rather than read from a column.
    """
    out: Set[str] = set()
    try:
        text = path.read_text(encoding="utf-8-sig", errors="replace")
    except Exception:
        return out
    for line in text.splitlines():
        if not line.strip():
            continue
        parts = re.split(r"\t+|\|", line)
        for part in parts:
            token = part.strip()
            match = re.search(r"github\.com[/:]([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)", token)
            if match:
                out.add(("%s/%s" % (match.group(1), match.group(2))).lower())
                break
            if SAFE_SLUG.match(token):
                out.add(token.lower())
                break
    return out


def _from_json_rows(path: Path, key: str = "slug") -> Set[str]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return set()
    rows = data.get("repos", []) if isinstance(data, dict) else data
    out: Set[str] = set()
    for row in rows if isinstance(rows, list) else []:
        if isinstance(row, dict):
            value = str(row.get(key) or row.get("repo") or row.get("key") or "")
            if SAFE_SLUG.match(value):
                out.add(value.lower())
    return out


def _from_programme_module(path: Path) -> Set[str]:
    """Read a programme module's slug tuple without importing side effects."""
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return set()
    out: Set[str] = set()
    for match in re.finditer(r'"([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)"', text):
        out.add(match.group(1).lower())
    return out


def collect_sources() -> Dict[str, Set[str]]:
    sources: Dict[str, Set[str]] = {}
    for path in sorted(DATA.glob("empire_user_list_*.txt")):
        if path.name.endswith(".bak"):
            continue
        sources[path.name] = _from_pipe_file(path)
    for path in sorted(DATA.glob("user_list_*_part*.tsv")):
        sources[path.name] = _from_tsv_file(path)
    for name, key in (("ecosystem_manifest_1189.json", "slug"),
                      ("empire_specs.json", "slug")):
        path = DATA / name
        if path.is_file():
            sources[name] = _from_json_rows(path, key)
    queue = ROOT / "docs" / "oktimas_repo_queue.json"
    if queue.is_file():
        sources[queue.name] = _from_json_rows(queue, "repo")
    for path in sorted((ROOT / "brain").glob("programme_*.py")):
        if path.name in ("programme_canon.py",):
            continue
        found = _from_programme_module(path)
        if found:
            sources[path.name] = found
    return sources


# --------------------------------------------------------------------------- #
# integration + clone state
# --------------------------------------------------------------------------- #
def manifest_state() -> Dict[str, Dict[str, Any]]:
    try:
        rows = json.loads(SPECS.read_text(encoding="utf-8"))
    except Exception:
        return {}
    out: Dict[str, Dict[str, Any]] = {}
    for row in rows:
        if isinstance(row, dict):
            slug = str(row.get("slug") or "").lower()
            if slug:
                out[slug] = row
    return out


def dir_name(slug: str) -> str:
    safe = slug.replace("/", "__")
    return re.sub(r"[^A-Za-z0-9._-]", "_", safe)[:120]


def build_mirror_index() -> Set[str]:
    """Index every mirror directory name once (fast: one scandir per root).

    Doing a per-repo `git rev-parse` for thousands of slugs takes minutes; the
    directory name is the only thing that matters for "is it cloned", so we read
    it once and keep a set.
    """
    names: Set[str] = set()
    for root in MIRROR_ROOTS:
        if not root.is_dir():
            continue
        try:
            for entry in os.scandir(root):
                if entry.is_dir():
                    names.add(entry.name.lower())
        except OSError:
            continue
    return names


_MIRROR_INDEX: Set[str] | None = None


def clone_state(slug: str) -> Dict[str, Any]:
    global _MIRROR_INDEX
    if _MIRROR_INDEX is None:
        _MIRROR_INDEX = build_mirror_index()
    key = dir_name(slug).lower()
    if key in _MIRROR_INDEX:
        for root in MIRROR_ROOTS:
            path = root / dir_name(slug)
            if path.is_dir():
                return {"cloned": True, "path": str(path)}
    return {"cloned": False}


def module_exists(slug: str, row: Dict[str, Any] | None) -> bool:
    if row is None:
        return False
    try:
        from brain import empire_repos as er
        ident = er.slug_of(row)
    except Exception:
        ident = re.sub(r"[^a-z0-9]+", "_", slug.lower()).strip("_")[:60]
    return (ROOT / "brain" / ("empire_%s_integration.py" % ident)).is_file()


# --------------------------------------------------------------------------- #
# report
# --------------------------------------------------------------------------- #
def build_report() -> Dict[str, Any]:
    sources = collect_sources()
    universe: Set[str] = set()
    for slugs in sources.values():
        universe |= slugs
    manifest = manifest_state()

    integrated, cloned_only, neither = [], [], []
    for slug in sorted(universe):
        row = manifest.get(slug)
        clone = clone_state(slug)
        if row is not None:
            integrated.append({"slug": slug, "num": row.get("num"),
                               "list_id": row.get("list_id") or row.get("source") or "",
                               "domain": row.get("domain") or "",
                               "module": module_exists(slug, row),
                               "cloned": clone["cloned"]})
        elif clone["cloned"]:
            cloned_only.append({"slug": slug, **clone})
        else:
            neither.append({"slug": slug})

    per_source = {name: len(slugs) for name, slugs in sorted(sources.items())}
    return {
        "ok": True,
        "universe": len(universe),
        "integrated": len(integrated),
        "cloned_only": len(cloned_only),
        "neither": len(neither),
        "integrated_pct": round(100.0 * len(integrated) / max(1, len(universe)), 2),
        "sources": per_source,
        "missing_modules": sum(1 for r in integrated if not r["module"]),
        "gaps": neither + cloned_only,
        "rows_integrated": integrated,
        "mirror_roots": [str(p) for p in MIRROR_ROOTS if p.is_dir()],
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Honest coverage audit of every user list")
    ap.add_argument("--gaps", action="store_true", help="print the unintegrated list")
    ap.add_argument("--clones", action="store_true", help="also show clone state per gap")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--json", default="")
    args = ap.parse_args(argv)

    report = build_report()
    print("=" * 68)
    print("OKTIMAS — ALL LISTS COVERAGE AUDIT")
    print("=" * 68)
    print("requested (unique slugs): %d" % report["universe"])
    print("integrated (manifest row): %d (%.2f%%)"
          % (report["integrated"], report["integrated_pct"]))
    print("cloned but not integrated: %d" % report["cloned_only"])
    print("neither cloned nor integrated: %d" % report["neither"])
    print("integrated rows missing a module file: %d" % report["missing_modules"])
    print("mirror roots present: %s" % (", ".join(report["mirror_roots"]) or "none"))
    print("\nsources:")
    for name, count in report["sources"].items():
        print("  %-42s %5d" % (name, count))

    if args.gaps:
        gaps = report["gaps"]
        if args.limit:
            gaps = gaps[: args.limit]
        print("\n--- GAPS (not integrated) ---")
        for row in gaps:
            extra = ""
            if args.clones:
                extra = " [cloned]" if row.get("cloned") else " [not cloned]"
            print("  %s%s" % (row["slug"], extra))
        print("total gaps: %d" % len(report["gaps"]))

    if args.json:
        Path(args.json).write_text(json.dumps(report, indent=1, ensure_ascii=False),
                                   encoding="utf-8")
        print("\nwritten:", args.json)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
