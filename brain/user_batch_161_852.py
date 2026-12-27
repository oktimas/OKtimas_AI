"""User batch #161-#852 — the exact 692-repo list Hassan gave (2026-12-06).

This module is the *source of truth* for the third Empire list.  It never
renumbers, never merges and never invents a repo: the numbers are exactly the
numbers in the user's message, the slugs are exactly what the user wrote.

File layout (append-only, one row per line, `num|owner/repo|Name`):
    brain/data/empire_user_list_161_852.txt

Why a separate module: the 550-immutable anchor (`programme_canon_550.py`), its
approved extensions (`programme_extensions.py`) and the 221-860 batch each use
their own numbering.  This batch overlaps those numbers (e.g. #221 here is
VoltAgent, while #221 in the 221-860 batch was Starship), so the lists are kept
apart on purpose and `overlap_report()` tells the truth about what is already
integrated.

Public API:
    rows()            -> list[{num, slug, name, url}]
    by_num()          -> {num: row}
    by_slug()         -> {slug_lower: row}
    overlap_report()  -> per-repo integration status (existing / new / variant)
    status()          -> counts
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[1]
LIST_FILE = ROOT / "brain" / "data" / "empire_user_list_161_852.txt"
SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
MANIFEST_1189 = ROOT / "brain" / "data" / "ecosystem_manifest_1189.json"
QUEUE_814 = ROOT / "docs" / "oktimas_repo_queue.json"

EXPECTED_COUNT = 692
EXPECTED_FIRST = 161
EXPECTED_LAST = 852


# --------------------------------------------------------------------------- #
# loading
# --------------------------------------------------------------------------- #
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
        if len(parts) < 3:
            continue
        num_raw = parts[0].lstrip("\ufeff").strip()
        slug, name = parts[1].strip(), "|".join(parts[2:]).strip()
        if not slug or "/" not in slug:
            continue
        try:
            num = int(num_raw)
        except ValueError:
            continue
        rows.append({
            "num": num,
            "slug": slug,
            "slug_lower": slug.lower(),
            "name": name or slug.split("/", 1)[1],
            "url": "https://github.com/" + slug,
            "source": "user list 161-852 (2026-12-06)",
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
    """Same identifier rule as brain.empire_repos.slug_of / programme_canon."""
    ident = re.sub(r"[^a-z0-9]+", "_", slug.lower()).strip("_")[:60]
    return ("r" + ident) if (not ident or ident[0].isdigit()) else ident


# --------------------------------------------------------------------------- #
# what already exists?
# --------------------------------------------------------------------------- #
def _slug_set_from_json(path: Path, key: str = "slug") -> set:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return set()
    out = set()
    if isinstance(data, dict):
        data = data.get("repos", [])
    if not isinstance(data, list):
        return set()
    for row in data:
        if isinstance(row, dict):
            value = str(row.get(key) or "")
            if value:
                out.add(value.lower())
    return out


def _anchor_slugs() -> set:
    try:
        from brain.programme_canon_550 import SLUGS
        return {s.lower() for s in SLUGS}
    except Exception:
        return set()


def _extension_slugs() -> set:
    try:
        from brain.programme_extensions import EXTRA_SLUGS
        return {s.lower() for s in EXTRA_SLUGS}
    except Exception:
        return set()


def _manifest_slugs() -> set:
    return _slug_set_from_json(SPECS_FILE)


def _batch_221_860_slugs() -> set:
    try:
        from brain import user_batch_221_860 as ub
        return {r["slug_lower"] for r in ub.rows()}
    except Exception:
        return set()


def _coverage_slugs() -> set:
    """The 1,189-repo ecosystem manifest (an older user list)."""
    return _slug_set_from_json(MANIFEST_1189)


def _queue_814_slugs() -> set:
    try:
        data = json.loads(QUEUE_814.read_text(encoding="utf-8"))
    except Exception:
        return set()
    out = set()
    if isinstance(data, list):
        for row in data:
            if isinstance(row, dict):
                key = str(row.get("key") or row.get("repo") or "")
                if key:
                    out.add(key.lower())
    return out


def _module_exists(ident: str) -> bool:
    return (ROOT / "brain" / ("empire_%s_integration.py" % ident)).exists()


def _root_stub_exists(ident: str) -> bool:
    """Older waves wrote `empire_<owner>_<name>_integration.py` at the repo root."""
    for path in ROOT.glob("empire_*_integration.py"):
        if path.stem.startswith("empire_" + ident):
            return True
    return False


def _tool_exists(slug: str) -> bool:
    try:
        from brain import tool_registry as tr
        tools = getattr(tr, "TOOLS", {}) or {}
        ident = module_id(slug)
        return any(k == ident or k == "empire_" + ident for k in tools)
    except Exception:
        return False


def _clone_exists(slug: str) -> bool:
    owner, name = slug.split("/", 1)
    safe = (owner + "__" + name).replace("/", "_")
    return (Path("D:/OKTIMAS_REPOS") / safe).is_dir()


def classify(row: Dict[str, Any], known: Dict[str, set] | None = None) -> Dict[str, Any]:
    """Honest status for one requested repo (no guessing, evidence only)."""
    slug = row["slug_lower"]
    ident = module_id(row["slug"])
    sets = known or {
        "anchor": _anchor_slugs(),
        "extensions": _extension_slugs(),
        "manifest": _manifest_slugs(),
        "batch_221_860": _batch_221_860_slugs(),
        "coverage_1189": _coverage_slugs(),
        "queue_814": _queue_814_slugs(),
    }
    anchor = slug in sets["anchor"]
    extension = slug in sets["extensions"]
    manifest = slug in sets["manifest"]
    batch = slug in sets["batch_221_860"]
    coverage = slug in sets["coverage_1189"]
    queue = slug in sets["queue_814"]
    module = _module_exists(ident)
    stub = _root_stub_exists(ident)
    tool = _tool_exists(slug)
    clone = _clone_exists(slug)

    if module and manifest:
        state = "integrated-full"        # empire module + manifest row
    elif module:
        state = "module-only"            # module exists, no manifest row
    elif stub:
        state = "stub-only"              # old shallow stub: info/memory, no run()
    elif anchor or extension or batch or manifest:
        state = "canonical-pending"      # requested before, module missing
    elif coverage or queue:
        state = "known-elsewhere"        # in another user list, not yet built
    else:
        state = "new"                    # never seen
    return {
        "num": row["num"], "slug": row["slug"], "name": row["name"],
        "ident": ident, "state": state,
        "in_550_anchor": anchor, "in_extensions": extension,
        "in_manifest": manifest, "in_batch_221_860": batch,
        "in_coverage_1189": coverage, "in_queue_814": queue,
        "module_exists": module, "root_stub_exists": stub,
        "tool_registered": tool, "clone_exists": clone,
    }


def overlap_report() -> List[Dict[str, Any]]:
    known = {
        "anchor": _anchor_slugs(),
        "extensions": _extension_slugs(),
        "manifest": _manifest_slugs(),
        "batch_221_860": _batch_221_860_slugs(),
        "coverage_1189": _coverage_slugs(),
        "queue_814": _queue_814_slugs(),
    }
    return [classify(r, known) for r in rows()]


def status() -> Dict[str, Any]:
    report = overlap_report()
    counts: Dict[str, int] = {}
    for row in report:
        counts[row["state"]] = counts.get(row["state"], 0) + 1
    return {
        "ok": True,
        "file": str(LIST_FILE),
        "requested_total": len(report),
        "expected_total": EXPECTED_COUNT,
        "range": [EXPECTED_FIRST, EXPECTED_LAST],
        "states": dict(sorted(counts.items())),
        "already_present": sum(v for k, v in counts.items() if k in
                               ("integrated-full", "module-only", "stub-only",
                                "canonical-pending")),
        "covered_total": sum(v for k, v in counts.items()
                             if k in ("integrated-full", "module-only")),
        "known_elsewhere": counts.get("known-elsewhere", 0),
        "brand_new": counts.get("new", 0),
        "clone_present": sum(1 for r in report if r["clone_exists"]),
        "gate": "RED" if len(report) != EXPECTED_COUNT else "GREEN",
    }


def tool_user_batch(op: str = "status", limit: int = 40) -> Dict[str, Any]:
    """Agent entry point: batch status, or the per-repo classification table."""
    try:
        mode = str(op or "status").strip().lower()
        if mode in ("status", "counts"):
            return status()
        if mode in ("list", "report", "all"):
            return {"ok": True, "rows": overlap_report()[: max(1, min(int(limit), 692))]}
        if mode == "new":
            return {"ok": True, "rows": [r for r in overlap_report() if r["state"] == "new"]}
        if mode in ("pending", "todo"):
            return {"ok": True, "rows": [r for r in overlap_report()
                                         if r["state"] not in ("integrated-full", "module-only")]}
        return {"ok": False, "error": "op: status | list | new | pending"}
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": "%s: %s" % (type(exc).__name__, exc)}


__all__ = ["rows", "by_num", "by_slug", "module_id", "classify", "overlap_report",
           "status", "tool_user_batch", "LIST_FILE", "EXPECTED_COUNT"]
