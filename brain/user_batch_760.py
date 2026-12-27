"""Hassan's fifth repo list (Batch 13, 2026-12-06) — verified rows only.

The user pasted 760 numbered rows.  That paste is not directly usable as a
slug list:

* some rows carry a repository *sub*-path (`.../tree/main/moveit_ros/...`);
* some rows point at a whole GitHub *organisation* (`https://github.com/tulip/`)
  or carry no link at all;
* some rows are the same repository twice (Ray / Ray Tune, Vonage, MessageBird);
* the numbering has gaps (no #606-#607, no #321-#330 ...) and repeats.

So the paste is kept verbatim in three part files and resolved in two stages:

    brain/data/empire_user_list_760_raw_p{1,2,3}.txt   exact paste, in order
    scripts/verify_lesson_760_repos.py                 GitHub API: exists? licence?
    brain/data/empire_lesson_760_repos.json            evidence per row
    brain/data/empire_user_list_760.txt                final list: num|owner/repo

`rows()` reads the final list.  `unresolved()` and `duplicates()` keep the
honest accounting of everything that did not become a repo row.

Public API:
    rows() / by_num() / by_slug()
    unresolved() / duplicates()
    overlap_report() / status() / missing()
    tool_user_batch_760(op, limit)
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "brain" / "data"
LIST_FILE = DATA / "empire_user_list_760.txt"
RAW_PARTS = (
    DATA / "empire_user_list_760_raw_p1.txt",
    DATA / "empire_user_list_760_raw_p2.txt",
    DATA / "empire_user_list_760_raw_p3.txt",
)
EVIDENCE_FILE = DATA / "empire_lesson_760_repos.json"
SPECS_FILE = DATA / "empire_specs.json"

EXPECTED_COUNT = 760
LIST_ID = "760"
_SLUG_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")


def _raw_lines() -> List[str]:
    out: List[str] = []
    for path in RAW_PARTS:
        try:
            text = path.read_text(encoding="utf-8-sig", errors="replace")
        except Exception:
            continue
        for line in text.splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "|" in line:
                line = line.split("|", 1)[1].strip()
            line = re.sub(r"\s*\((check|caro|karo).*$", "", line, flags=re.I).strip()
            if not line or line == "-":
                continue
            # drop a repository sub-path: owner/repo/tree/main/...
            parts = [p for p in line.split("/") if p]
            if len(parts) > 2:
                line = "/".join(parts[:2])
            out.append(line)
    return out


def evidence() -> Dict[str, Dict[str, Any]]:
    try:
        rows = json.loads(EVIDENCE_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {}
    if not isinstance(rows, list):
        return {}
    return {str(r.get("slug", "")).lower(): r for r in rows if isinstance(r, dict)}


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
            "source": "user list 760 (Batch 13, 2026-12-06)",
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
# honest accounting of the paste
# --------------------------------------------------------------------------- #
def unresolved() -> List[Dict[str, Any]]:
    """Paste rows that never became a repo row, with the reason."""
    final = {r["slug_lower"] for r in rows()}
    ev = evidence()
    out: List[Dict[str, Any]] = []
    seen_pairs = set()
    for raw in _raw_lines():
        key = raw.lower()
        if key in final:
            continue
        if "/" not in raw:
            reason = "organisation or no repository path in the pasted link"
        else:
            entry = ev.get(key, {})
            if entry.get("status") == "not_found":
                reason = "GitHub API 404 — repository does not exist under this name"
            elif entry.get("duplicate_of"):
                reason = "duplicate of %s" % entry["duplicate_of"]
            else:
                reason = "not resolved"
        if (key, reason) in seen_pairs:
            continue
        seen_pairs.add((key, reason))
        out.append({"raw": raw, "reason": reason})
    return out


def duplicates() -> List[Dict[str, Any]]:
    ev = evidence()
    return [{"slug": r.get("slug"), "full_name": r.get("full_name"),
             "duplicate_of": r.get("duplicate_of")}
            for r in ev.values() if r.get("duplicate_of")]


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
    out: Dict[str, Path] = {}
    for base in (ROOT / "brain", ROOT):
        try:
            for path in base.glob("empire_*_integration.py"):
                key = path.name[len("empire_"):-len("_integration.py")]
                out.setdefault(key, path)
        except Exception:
            continue
    return out


def overlap_report() -> List[Dict[str, Any]]:
    canon = _canonical()
    manifest = _manifest_rows()
    modules = _module_files()
    out: List[Dict[str, Any]] = []
    for row in rows():
        slug = row["slug_lower"]
        ident = module_id(row["slug"])
        module = modules.get(ident)
        in_manifest = slug in manifest
        in_canon = slug in canon
        if module is not None and in_manifest:
            state = "integrated-full"
        elif in_canon:
            state = "canonical-pending"
        elif in_manifest:
            state = "manifest-only"
        else:
            state = "new"
        out.append({
            "num": row["num"], "slug": row["slug"], "state": state,
            "in_canon": in_canon, "in_manifest": in_manifest,
            "module_exists": module is not None,
            "module": str(module.relative_to(ROOT)) if module else "",
            "domain": str(manifest.get(slug, {}).get("domain", "")),
            "license": str(manifest.get(slug, {}).get("license", "unverified")),
        })
    return out


def status() -> Dict[str, Any]:
    report = overlap_report()
    counts: Dict[str, int] = {}
    for row in report:
        counts[row["state"]] = counts.get(row["state"], 0) + 1
    return {
        "list": LIST_ID,
        "rows": len(report),
        "pasted_rows": len(_raw_lines()),
        "unresolved": len(unresolved()),
        "duplicates_dropped": len(duplicates()),
        "states": counts,
        "already_in_programme": sum(1 for r in report if r["in_canon"]),
        "fully_integrated": counts.get("integrated-full", 0),
        "still_missing": sum(1 for r in report if r["state"] in ("new", "canonical-pending")),
    }


def missing() -> List[Dict[str, Any]]:
    return [r for r in overlap_report() if r["state"] in ("new", "canonical-pending")]


def tool_user_batch_760(op: str = "status", limit: int = 40) -> Dict[str, Any]:
    """Agent-facing tracker for the Batch 13 list (status | audit | list | missing | unresolved)."""
    mode = str(op or "status").strip().lower()
    rows_all = rows()
    limit = max(1, min(int(limit or 40), len(rows_all) or 1))
    if mode in ("status", "counts"):
        return {"ok": True, **status()}
    if mode in ("audit", "overlap"):
        return {"ok": True, "rows": len(rows_all), "report": overlap_report()[:limit],
                "note": "states: integrated-full | canonical-pending | manifest-only | new"}
    if mode in ("list", "rows", "all"):
        return {"ok": True, "total": len(rows_all), "rows": rows_all[:limit]}
    if mode in ("missing", "todo", "queue"):
        todo = missing()
        return {"ok": True, "total": len(todo), "rows": todo[:limit]}
    if mode in ("unresolved", "skipped"):
        todo = unresolved()
        return {"ok": True, "total": len(todo), "rows": todo[:limit]}
    return {"ok": False, "error": "op: status | audit | list | missing | unresolved"}


__all__ = ["rows", "by_num", "by_slug", "module_id", "unresolved", "duplicates",
           "overlap_report", "status", "missing", "tool_user_batch_760",
           "EXPECTED_COUNT", "LIST_ID"]
