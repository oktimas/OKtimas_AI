"""Vendor / capability tier for Hassan's ninth list (650d) — facts from clones.

The native tier (`brain/empire_<slug>_integration.py`) never copies upstream
code.  This module exposes the *evidence* layer built by
`scripts/build_vendor_index.py`: per clone it says which licence was actually
found in the tree, how that licence maps to a vendoring decision, what language
the repo is written in, which manifests/entrypoints exist, and whether a real
working tree is on disk.

No upstream source is copied here — only a JSON index of facts, plus lookups.

    vendor_index()                    -> whole payload
    vendor_lookup("actions/checkout") -> one record or None
    vendor_summary()                  -> counts by vendoring class / language
    tool_empire_vendor("summary")     -> registry-facing dict
    tool_empire_vendor("lookup", slug="actions/checkout")
    tool_empire_vendor("list", klass="strong-copyleft-review", limit=20)
    tool_empire_vendor("gaps")        -> repos without a local working tree
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT = Path(__file__).resolve().parents[1]
INDEX_FILE = ROOT / "brain" / "data" / "empire_vendor_650d.json"
LIST_ID = "650d"

CLASSES = (
    "public-domain",
    "permissive-attribution",
    "weak-copyleft-review",
    "strong-copyleft-review",
    "unknown",
)

_INDEX: Optional[Dict[str, Any]] = None


def vendor_index() -> Dict[str, Any]:
    """Load the index once; a missing/ragged file yields an honest empty payload."""
    global _INDEX
    if _INDEX is not None:
        return _INDEX
    try:
        data = json.loads(INDEX_FILE.read_text(encoding="utf-8"))
    except Exception:
        data = {}
    if not isinstance(data, dict) or "repos" not in data:
        data = {"count": 0, "available_locally": 0, "counts": {}, "repos": {}}
    _INDEX = data
    return _INDEX


def vendor_lookup(slug: str) -> Optional[Dict[str, Any]]:
    """One repo record (case-insensitive slug) or None."""
    repos = vendor_index().get("repos") or {}
    key = str(slug or "").strip().lower()
    if key in repos:
        return repos[key]
    for k, v in repos.items():
        if k.lower() == key:
            return v
    return None


def vendor_summary() -> Dict[str, Any]:
    """Honest aggregate view: how many facts, by class, by language, by locality."""
    idx = vendor_index()
    repos = idx.get("repos") or {}
    by_class: Dict[str, int] = {c: 0 for c in CLASSES}
    by_lang: Dict[str, int] = {}
    local = 0
    with_manifest = 0
    with_license = 0
    for rec in repos.values():
        by_class[str(rec.get("vendoring") or "unknown")] = \
            by_class.get(str(rec.get("vendoring") or "unknown"), 0) + 1
        lang = str(rec.get("language") or "unknown")
        by_lang[lang] = by_lang.get(lang, 0) + 1
        local += 1 if rec.get("available_locally") else 0
        with_manifest += 1 if rec.get("manifests") else 0
        with_license += 1 if rec.get("license") else 0
    return {
        "list_id": LIST_ID,
        "generated_at": idx.get("generated_at", ""),
        "repos": len(repos),
        "available_locally": local,
        "license_found": with_license,
        "manifests_found": with_manifest,
        "by_class": by_class,
        "by_language": dict(sorted(by_lang.items(), key=lambda kv: -kv[1])[:15]),
    }


def vendor_gaps(limit: int = 50) -> List[Dict[str, Any]]:
    """Repos whose clone is metadata-only (no working tree to inspect)."""
    repos = vendor_index().get("repos") or {}
    out = []
    for slug, rec in sorted(repos.items()):
        if rec.get("available_locally"):
            continue
        out.append({"slug": slug, "user_num": rec.get("user_num"),
                    "domain": rec.get("domain"), "phase": rec.get("clone_phase"),
                    "why": rec.get("read_error", "no working tree")})
        if len(out) >= limit:
            break
    return out


def tool_empire_vendor(action: str = "summary", slug: str = "",
                       klass: str = "", limit: int = 20, **kwargs: Any) -> Dict[str, Any]:
    """Registry entry: summary | lookup | list | gaps."""
    act = str(action or "summary").strip().lower()
    limit = max(1, min(int(limit or 20), 200))
    if act == "lookup":
        rec = vendor_lookup(slug)
        return {"ok": bool(rec), "slug": slug, "repo": rec}
    if act == "list":
        repos = vendor_index().get("repos") or {}
        want = str(klass or "").strip().lower()
        rows = [r for r in repos.values()
                if not want or str(r.get("vendoring", "")).lower() == want]
        rows.sort(key=lambda r: r.get("slug", ""))
        return {"ok": True, "count": len(rows), "class": want or "all",
                "rows": rows[:limit]}
    if act == "gaps":
        rows = vendor_gaps(limit=limit)
        return {"ok": True, "count": len(rows), "rows": rows}
    return {"ok": True, **vendor_summary()}


__all__ = ["LIST_ID", "CLASSES", "vendor_index", "vendor_lookup",
           "vendor_summary", "vendor_gaps", "tool_empire_vendor"]
