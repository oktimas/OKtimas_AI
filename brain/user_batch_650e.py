"""Hassan's tenth list (#1-#650, batch **650e**, 2026-12-10) — agent platforms,
demos and the data/AI infra around them.  Exact, never renumbered.

Source of truth (all four files are shipped in the repo):

    brain/data/empire_user_list_650e.txt            num|owner/repo|flag
    brain/data/empire_batch_650e_url_check.json     live GitHub answer per row
    brain/data/empire_batch_650e_heads.json         383 upstream repos whose HEAD
                                                   was really resolved (pinned)
    brain/data/empire_batch_650e_resolution.json    row -> upstream map, rebuilt
                                                   deterministically on 2026-12-18
                                                   by scripts/resolve_lesson_650e_strict.py

Measured facts this module refuses to hide:

* **650 rows**, numbers 1..650, flags `q` (the user wrote "check karo") or none;
* **48 slugs exist exactly as written** (measured 2026-12-10, re-used verbatim);
* **150 rows** map to a pinned upstream after a strict name match (identical
  normalised repo name, `demo`/`example`/`sample` tokens removed, same-owner
  tie-break, ambiguity resolved to *nothing*) — see `resolution.json["rule"]`;
* the other **452 rows** have no provable upstream and are reported as `none`
  with the reason (`no-match` or `ambiguous`) — nothing is invented;
* `383` distinct upstream repos are pinned for this list; the manifest owns the
  ones an earlier list already seeded.

The old `empire_batch_650e_aliases.json` is kept for history only: its 338
"aliases" point at `*/demo*` example repos and were rejected by the strict pass.

Public API (the contract `tests/test_empire_batch_650e.py` checks):

    rows() / repo_rows() / unresolved() / by_num() / by_slug()
    resolution(num) / domain_for(num) / sections() / status() / missing()
    tool_user_batch_650e(action="status", num=0, limit=40)
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[1]
LIST_FILE = ROOT / "brain" / "data" / "empire_user_list_650e.txt"
CHECK_FILE = ROOT / "brain" / "data" / "empire_batch_650e_url_check.json"
HEADS_FILE = ROOT / "brain" / "data" / "empire_batch_650e_heads.json"
RESOLUTION_FILE = ROOT / "brain" / "data" / "empire_batch_650e_resolution.json"
SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"

EXPECTED_COUNT = 650
LIST_ID = "650e"
DIRECT_EXPECTED = 48          # measured by scripts/verify_lesson_650e_urls.py
FALLBACK_DOMAIN = "agent-sdk"  # registered domain, used only for `none` rows


# --------------------------------------------------------------------------- #
# evidence files
# --------------------------------------------------------------------------- #
def _load(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except Exception:
        return default


def _resolution() -> Dict[int, Dict[str, Any]]:
    data = _load(RESOLUTION_FILE, {})
    rows = data.get("rows") if isinstance(data, dict) else {}
    if isinstance(rows, dict):
        return {int(k): v for k, v in rows.items() if isinstance(v, dict)}
    if isinstance(rows, list):
        return {int(r["num"]): r for r in rows if isinstance(r, dict) and "num" in r}
    return {}


def _check_rows() -> Dict[int, Dict[str, Any]]:
    data = _load(CHECK_FILE, {})
    rows = data.get("rows") if isinstance(data, dict) else {}
    if isinstance(rows, dict):
        return {int(k): v for k, v in rows.items() if isinstance(v, dict)}
    if isinstance(rows, list):
        return {int(r["num"]): r for r in rows if isinstance(r, dict) and "num" in r}
    return {}


def pinned_repos() -> List[str]:
    """Every upstream repo whose HEAD was really resolved for this list."""
    heads = _load(HEADS_FILE, {})
    heads = heads.get("heads") if isinstance(heads, dict) else {}
    return list(heads) if isinstance(heads, dict) else []


def _curated_domains() -> Dict[int, str]:
    try:
        from brain.lesson_650e_specs import SPECS
    except Exception:
        return {}
    return {int(num): str(domain) for num, (domain, _summary) in SPECS.items()}


# --------------------------------------------------------------------------- #
# the list
# --------------------------------------------------------------------------- #
def _parse() -> List[Dict[str, Any]]:
    """The 650 rows exactly as pasted (num, listed slug, flag) — never repaired."""
    rows: List[Dict[str, Any]] = []
    try:
        text = LIST_FILE.read_text(encoding="utf-8-sig", errors="replace")
    except Exception:
        return rows
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = re.split(r"\t+|\|", line)
        if len(parts) < 2:
            continue
        num_raw, slug = parts[0].strip(), parts[1].strip()
        if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", slug):
            continue
        flag = ""
        for tail in parts[2:]:
            t = tail.strip().lower()
            if t in ("q", "x"):
                flag = t
        try:
            num = int(num_raw)
        except ValueError:
            continue
        rows.append({"num": num, "listed": slug, "flag": flag})
    rows.sort(key=lambda r: r["num"])
    return rows


_ROWS: List[Dict[str, Any]] | None = None


def rows() -> List[Dict[str, Any]]:
    """Every row with its verified resolution attached (`listed` kept verbatim)."""
    global _ROWS
    if _ROWS is not None:
        return _ROWS
    resolution = _resolution()
    checks = _check_rows()
    out: List[Dict[str, Any]] = []
    for row in _parse():
        num = row["num"]
        listed = row["listed"]
        res = resolution.get(num) or {}
        chk = checks.get(num) or {}
        how = str(res.get("how") or ("direct" if chk.get("status") == "ok" else "none"))
        merged: Dict[str, Any] = {
            "num": num,
            "listed": listed,
            "listed_as": listed,
            "flag": row["flag"],
            "url": "https://github.com/" + listed,
            "source": "user list 650e (2026-12-10)",
            "how": how,
            "method": res.get("method") or ("exact" if how == "direct" else "unresolved"),
            "github_status": str(chk.get("status") or "unchecked"),
        }
        if how in ("direct", "alias"):
            merged.update({
                "slug": str(res.get("slug") or chk.get("full_name") or listed),
                "license": res.get("license") or chk.get("license") or "",
                "size_kb": int(res.get("size_kb") or chk.get("size_kb") or 0),
                "archived": bool(res.get("archived") or chk.get("archived")),
            })
            if merged["slug"].lower() != listed.lower():
                merged["renamed_upstream"] = True
        else:
            merged.update({
                "slug": "",
                "reason": res.get("reason")
                          or "404 on GitHub and no verified repo behind the row",
            })
            if res.get("candidates"):
                merged["candidates"] = list(res["candidates"])
        out.append(merged)
    _ROWS = out
    return _ROWS


def repo_rows() -> List[Dict[str, Any]]:
    """Rows with a verified upstream repo (direct or strict-name alias)."""
    return [r for r in rows() if r["how"] in ("direct", "alias")]


def unresolved() -> List[Dict[str, Any]]:
    """Rows with no provable upstream repo — reported, never invented."""
    return [r for r in rows() if r["how"] == "none"]


def by_num() -> Dict[int, Dict[str, Any]]:
    return {r["num"]: r for r in rows()}


def by_slug() -> Dict[str, Dict[str, Any]]:
    out: Dict[str, Dict[str, Any]] = {}
    for r in repo_rows():
        out.setdefault(r["slug"].lower(), r)
    return out


def resolution(num: int) -> Dict[str, Any]:
    """Resolution for one row (never raises on a bad number)."""
    row = by_num().get(int(num or 0))
    if not row:
        return {"num": int(num or 0), "how": "unknown", "slug": "",
                "reason": "row number not in this list"}
    return {k: row.get(k) for k in ("num", "listed", "how", "slug", "reason",
                                    "method", "license", "candidates", "github_status")}


# --------------------------------------------------------------------------- #
# domains + sections (derived from the curated specs, never hand-guessed twice)
# --------------------------------------------------------------------------- #
def domain_for(num: int) -> str:
    """Registered domain for one row: curated spec first, nearest spec otherwise."""
    curated = _curated_domains()
    if not curated:
        return FALLBACK_DOMAIN
    if num in curated:
        return curated[num]
    for delta in range(1, EXPECTED_COUNT):
        for probe in (num - delta, num + delta):
            if probe in curated:
                return curated[probe]
    return FALLBACK_DOMAIN


def sections() -> List[Dict[str, Any]]:
    """Contiguous runs of one domain — the ranges always cover 1..650 exactly."""
    out: List[Dict[str, Any]] = []
    current = None
    for num in range(1, EXPECTED_COUNT + 1):
        domain = domain_for(num)
        if current and current["domain"] == domain and current["to"] == num - 1:
            current["to"] = num
            current["rows"] += 1
            continue
        current = {"from": num, "to": num, "domain": domain, "rows": 1, "repos": 0}
        out.append(current)
    by_range = {r["num"] for r in repo_rows()}
    for sec in out:
        sec["repos"] = sum(1 for n in range(sec["from"], sec["to"] + 1) if n in by_range)
    return out


# --------------------------------------------------------------------------- #
# status
# --------------------------------------------------------------------------- #
def status() -> Dict[str, Any]:
    """Honest counts against the manifest on disk."""
    rows_ = rows()
    rr = repo_rows()
    unique = {r["slug"].lower() for r in rr}
    manifest = _load(SPECS_FILE, [])
    known = {str(s.get("slug", "")).lower() for s in manifest if isinstance(s, dict)}
    return {
        "ok": True,
        "list": LIST_ID,
        "rows": len(rows_),
        "expected": EXPECTED_COUNT,
        "resolved_direct": sum(1 for r in rows_ if r["how"] == "direct"),
        "resolved_alias": sum(1 for r in rows_ if r["how"] == "alias"),
        "no_upstream": len(unresolved()),
        "ambiguous": sum(1 for r in rows_ if r.get("method") == "ambiguous"),
        "repo_rows": len(rr),
        "unique_slugs": len(unique),
        "pinned_repos": len(pinned_repos()),
        "in_manifest": len([u for u in unique if u in known]),
        "missing_from_manifest": len([u for u in unique if u not in known]),
        "gate": "GREEN" if len(rows_) == EXPECTED_COUNT else "RED",
    }


def missing() -> List[Dict[str, Any]]:
    """Unique resolved rows whose repo is not in the manifest yet."""
    manifest = _load(SPECS_FILE, [])
    known = {str(s.get("slug", "")).lower() for s in manifest if isinstance(s, dict)}
    seen: set[str] = set()
    out: List[Dict[str, Any]] = []
    for r in repo_rows():
        key = r["slug"].lower()
        if key in known or key in seen:
            continue
        seen.add(key)
        out.append(r)
    return out


# --------------------------------------------------------------------------- #
# agent entry point
# --------------------------------------------------------------------------- #
def tool_user_batch_650e(action: str = "status", num: int = 0, limit: int = 40,
                         **_: Any) -> Dict[str, Any]:
    """Registry entry: status | sections | missing | unresolved | verified | pinned | resolve."""
    act = str(action or "status").strip().lower()
    if act in ("status", "counts"):
        return status()
    if act == "sections":
        return {"ok": True, "sections": sections()}
    if act == "missing":
        rows_ = missing()
        return {"ok": True, "count": len(rows_), "rows": rows_[:max(1, int(limit))]}
    if act in ("unresolved", "none"):
        rows_ = unresolved()
        return {"ok": True, "count": len(rows_), "rows": rows_[:max(1, int(limit))]}
    if act == "verified":
        rows_ = repo_rows()
        return {"ok": True, "count": len(rows_), "rows": rows_[:max(1, int(limit))]}
    if act == "pinned":
        pinned = pinned_repos()
        return {"ok": True, "count": len(pinned), "repos": pinned[:max(1, int(limit))]}
    if act == "resolve":
        return {"ok": True, **resolution(int(num or 0))}
    return {"ok": False,
            "error": "action: status | sections | missing | unresolved | verified | pinned | resolve"}


__all__ = ["EXPECTED_COUNT", "LIST_ID", "LIST_FILE", "DIRECT_EXPECTED",
           "rows", "repo_rows", "unresolved", "by_num", "by_slug", "resolution",
           "pinned_repos", "domain_for", "sections", "status", "missing",
           "tool_user_batch_650e"]
