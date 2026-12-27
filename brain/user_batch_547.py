"""Hassan's fourth repo list (#1-#547, 2026-12-06) — exact, never renumbered.

The list file is the source of truth:

    brain/data/empire_user_list_547.txt      num|owner/repo

This module never invents a repo and never merges numbers.  `overlap_report()`
tells the truth about what the workspace already contains, checked against real
files on disk:

    integrated-full   module exists (brain/ or repo root) and row is in the manifest
    canonical-pending requested in canon but no module yet
    manifest-only     row exists but canon does not request it
    cloned-only       only a local clone exists (repos/, _vendor/, external/)
    new               nothing found

Public API:
    rows() / by_num() / by_slug()
    overlap_report() / status() / missing()
"""
from __future__ import annotations

import importlib.util
import json
import re
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[1]
LIST_FILE = ROOT / "brain" / "data" / "empire_user_list_547.txt"
SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"

EXPECTED_COUNT = 547
LIST_ID = "547"


def _parse(path: Path) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    try:
        text = path.read_text(encoding="utf-8-sig", errors="replace")
    except Exception:
        return rows
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split("|")
        if len(parts) < 2:
            continue
        num_raw, slug = parts[0].strip(), parts[1].strip()
        name = "|".join(parts[2:]).strip()
        if not slug or "/" not in slug:
            continue
        try:
            num = int(num_raw)
        except ValueError:
            continue
        if not name:
            name = slug.split("/", 1)[1].replace("-", " ").replace("_", " ")
        rows.append({
            "num": num,
            "slug": slug,
            "slug_lower": slug.lower(),
            "name": name,
            "url": "https://github.com/" + slug,
            "source": "user list 547 (2026-12-06)",
        })
    rows.sort(key=lambda r: r["num"])
    return rows


_ROWS: List[Dict[str, Any]] | None = None


def rows() -> List[Dict[str, Any]]:
    global _ROWS
    if _ROWS is None:
        _ROWS = _parse(LIST_FILE)
    return _ROWS


def by_num() -> Dict[int, Dict[str, Any]]:
    return {r["num"]: r for r in rows()}


def by_slug() -> Dict[str, Dict[str, Any]]:
    return {r["slug_lower"]: r for r in rows()}


def module_id(slug: str) -> str:
    """Same identifier rule as brain.empire_repos.slug_of."""
    ident = re.sub(r"[^a-z0-9]+", "_", slug.lower()).strip("_")[:60]
    return ("r" + ident) if (not ident or ident[0].isdigit()) else ident


# --------------------------------------------------------------------------- #
# evidence on disk
# --------------------------------------------------------------------------- #
def _canonical() -> set:
    try:
        from brain.programme_canon import canonical_set
        return canonical_set()
    except Exception:
        return set()


def _manifest_rows() -> Dict[str, Dict[str, Any]]:
    try:
        from brain.empire_repos import specs
        return {str(r.get("slug", "")).lower(): r for r in specs()}
    except Exception:
        try:
            data = json.loads(SPECS_FILE.read_text(encoding="utf-8"))
            return {str(r.get("slug", "")).lower(): r for r in data if isinstance(r, dict)}
        except Exception:
            return {}


def _module_files() -> Dict[str, Path]:
    """identifier -> module path, from brain/ and the repo root (strays exist)."""
    out: Dict[str, Path] = {}
    for base in (ROOT / "brain", ROOT):
        try:
            for path in base.glob("empire_*_integration.py"):
                key = path.name[len("empire_"):-len("_integration.py")]
                out.setdefault(key, path)
        except Exception:
            continue
    return out


def _clone_dirs() -> set:
    names = set()
    for rel in ("repos", "external", "_vendor", "vendor"):
        base = ROOT / rel
        if not base.is_dir():
            continue
        for child in base.iterdir():
            if child.is_dir():
                names.add(child.name.lower().replace("__", "/"))
    return names


def overlap_report() -> List[Dict[str, Any]]:
    canon = _canonical()
    manifest = _manifest_rows()
    modules = _module_files()
    clones = _clone_dirs()
    out: List[Dict[str, Any]] = []
    for row in rows():
        slug = row["slug_lower"]
        ident = module_id(row["slug"])
        module = modules.get(ident)
        in_manifest = slug in manifest
        in_canon = slug in canon
        cloned = slug in clones or slug.replace("/", "__") in clones
        bridged = None
        if module is None:
            stem = row["slug"].split("/", 1)[1].lower()
            for candidate in (ROOT / "brain").glob("*integration.py"):
                if stem and stem.replace("-", "_") in candidate.name.lower():
                    bridged = candidate.name
                    break
        if module is not None and in_manifest:
            state = "integrated-full"
        elif in_canon:
            state = "canonical-pending"
        elif in_manifest:
            state = "manifest-only"
        elif cloned:
            state = "cloned-only"
        else:
            state = "new"
        out.append({
            "num": row["num"], "slug": row["slug"], "state": state,
            "in_canon": in_canon, "in_manifest": in_manifest,
            "module_exists": module is not None,
            "module": str(module.relative_to(ROOT)) if module else "",
            "cloned": cloned, "bridged_elsewhere": bridged or "",
            "domain": str(manifest.get(slug, {}).get("domain", "")),
            "license": str(manifest.get(slug, {}).get("license", "unverified")),
        })
    return out


def status() -> Dict[str, Any]:
    report = overlap_report()
    counts: Dict[str, int] = {}
    for row in report:
        counts[row["state"]] = counts.get(row["state"], 0) + 1
    return {"list": "547", "rows": len(report), "expected": EXPECTED_COUNT,
            "states": counts,
            "already_in_programme": sum(1 for r in report if r["in_canon"]),
            "fully_integrated": counts.get("integrated-full", 0),
            "still_missing": sum(1 for r in report if r["state"] in ("new", "canonical-pending"))}


def missing() -> List[Dict[str, Any]]:
    return [r for r in overlap_report() if r["state"] in ("new", "canonical-pending")]


def tool_user_batch_547(op: str = "status", limit: int = 40) -> Dict[str, Any]:
    """Agent-facing tracker for the 547 list (status | audit | list | missing)."""
    mode = str(op or "status").strip().lower()
    rows_all = rows()
    limit = max(1, min(int(limit or 40), len(rows_all) or 1))
    if mode in ("status", "counts"):
        return {"ok": True, **status()}
    if mode in ("audit", "overlap"):
        report = overlap_report()
        return {"ok": True, "rows": len(report), "report": report[:limit],
                "note": "states: integrated-full | canonical-pending | manifest-only | cloned-only | new"}
    if mode in ("list", "rows", "all"):
        return {"ok": True, "total": len(rows_all), "rows": rows_all[:limit]}
    if mode in ("missing", "todo", "queue"):
        todo = missing()
        return {"ok": True, "total": len(todo), "rows": todo[:limit]}
    return {"ok": False, "error": "op: status | audit | list | missing"}


__all__ = ["rows", "by_num", "by_slug", "module_id", "overlap_report", "status",
           "missing", "tool_user_batch_547", "EXPECTED_COUNT", "LIST_ID"]
