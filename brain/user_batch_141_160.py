"""Hassan's email / calendar / task repo list (#141-#160, 2026-12-17).

Exact, never renumbered.  Source of truth:

    brain/data/empire_user_list_141_160.txt        num|owner/repo

Three facts this module refuses to hide:

1. Every row was checked against the live GitHub API
   (`scripts/verify_batch_141_160_urls.py` -> `empire_batch_141_160_url_check.json`):
   20/20 resolve to a real repository.  Row #141 was pasted as
   `SpamScanner/mail-parser` (404) and resolves by explicit owner-typo alias to
   `SpamScope/mail-parser` (Apache-2.0).  Upstream renames are recorded:
   `collective/icalendar` -> `PyCalendar/icalendar` and
   `johannesjo/super-productivity` -> `super-productivity/super-productivity`.
2. 9 of the 20 repositories were already integrated by earlier lists
   (`empire_batch_141_160_status.json`: lists 920, 948, 1000, 650c, 760).
   They are *never* re-integrated; this module reports them as `integrated`
   with a pointer to the module that owns them.
3. 11 rows are genuinely new.  They are seeded with real file licence proof
   (`empire_batch_141_160_licenses.json`, 11/11 read from upstream licence
   files — including `python-caldav/caldav` dual `COPYING.APACHE` and
   `postalsys/emailengine` proprietary `LICENSE_EMAILENGINE.txt`) and a
   clean-room adapter — no upstream code copied.

Public API:
    rows() / repo_rows() / new_rows() / integrated_rows()
    by_num() / by_slug() / sections() / status() / missing()
    licence(num) / alias_rows() / tool_user_batch_141_160()
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[1]
LIST_FILE = ROOT / "brain" / "data" / "empire_user_list_141_160.txt"
STATUS_FILE = ROOT / "brain" / "data" / "empire_batch_141_160_status.json"
LICENCE_FILE = ROOT / "brain" / "data" / "empire_batch_141_160_licenses.json"
SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"

EXPECTED_COUNT = 20
LIST_ID = "141_160"

# (from, to, label) — the sections Hassan pasted, in his order.
SECTION_RANGES = (
    (141, 144, "email parsing & APIs"),
    (145, 150, "calendar, recurrence & CalDAV sync"),
    (151, 153, "tasks & productivity"),
    (154, 160, "email delivery, parsing & marketing"),
)


def _load(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def load_list() -> List[Dict[str, Any]]:
    """Rows exactly as Hassan pasted them (num + listed slug)."""
    out: List[Dict[str, Any]] = []
    try:
        text = LIST_FILE.read_text(encoding="utf-8")
    except Exception:
        return out
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "|" not in line:
            continue
        num, slug = line.split("|", 1)
        try:
            out.append({"num": int(num.strip()), "listed": slug.strip()})
        except ValueError:
            continue
    return out


def _status_map() -> Dict[int, Dict[str, Any]]:
    """Per-row verdicts.  Accepts list or dict shape, so a future refactor
    cannot silently blank the tracker."""
    data = _load(STATUS_FILE, {})
    rows_raw = data.get("rows") if isinstance(data, dict) else {}
    if isinstance(rows_raw, list):
        return {int(r["num"]): r for r in rows_raw if isinstance(r, dict) and "num" in r}
    if isinstance(rows_raw, dict):
        return {int(k): v for k, v in rows_raw.items()}
    return {}


def _licence_map() -> Dict[int, Dict[str, Any]]:
    data = _load(LICENCE_FILE, {})
    return {int(k): v for k, v in (data.get("rows") or {}).items()}


def rows() -> List[Dict[str, Any]]:
    """Every row with its live-GitHub verdict attached."""
    status = _status_map()
    licences = _licence_map()
    out = []
    for row in load_list():
        num = row["num"]
        st = dict(status.get(num) or {})
        merged = {
            "num": num,
            "listed_as": row["listed"],
            "canonical": st.get("canonical") or row["listed"],
            "verdict": st.get("verdict", "unchecked"),
            "github_status": st.get("github_status", "unchecked"),
            "listed_status": st.get("listed_status", st.get("github_status", "unchecked")),
            "resolution": st.get("resolution", "direct"),
            "note": st.get("note", ""),
            "renamed": bool(st.get("renamed")),
            "domain": st.get("domain", ""),
            "programme_slug": st.get("programme_slug", ""),
            "list_id": st.get("list_id", ""),
            "module": st.get("module", ""),
            "size_kb": st.get("size_kb", 0),
            "archived": bool(st.get("archived")),
            "default_branch": st.get("default_branch", ""),
            "description": st.get("description", ""),
            "stars": st.get("stars", 0),
        }
        lic = licences.get(num)
        if lic:
            merged.update({"license": lic.get("license"),
                           "license_verified": bool(lic.get("verified")),
                           "license_source": lic.get("license_source"),
                           "license_detail": lic.get("license_detail"),
                           "license_evidence": lic.get("evidence")})
        else:
            merged.setdefault("license", st.get("license") or "unverified")
        out.append(merged)
    return out


def repo_rows() -> List[Dict[str, Any]]:
    """Rows with a verified upstream repo."""
    return [r for r in rows() if r["github_status"] == "ok"]


def new_rows() -> List[Dict[str, Any]]:
    """Rows this batch owns (not present in any earlier list)."""
    return [r for r in rows() if r["verdict"] == "new"]


def integrated_rows() -> List[Dict[str, Any]]:
    """Rows an earlier list already owns — reported, never re-integrated."""
    return [r for r in rows() if r["verdict"] == "integrated"]


def alias_rows() -> List[Dict[str, Any]]:
    """Rows whose pasted slug differs from the canonical GitHub repo."""
    return [r for r in rows()
            if r["listed_as"].lower() != r["canonical"].lower()
            or r.get("resolution") not in ("", "direct")]


def by_num() -> Dict[int, Dict[str, Any]]:
    return {r["num"]: r for r in rows()}


def by_slug() -> Dict[str, Dict[str, Any]]:
    out: Dict[str, Dict[str, Any]] = {}
    for r in rows():
        if r["canonical"]:
            out.setdefault(r["canonical"].lower(), r)
    return out


def licence(num: int) -> Dict[str, Any]:
    """Licence evidence for one row (file proof first, metadata otherwise)."""
    return _licence_map().get(int(num)) or {}


def sections() -> List[Dict[str, Any]]:
    out = []
    for lo, hi, label in SECTION_RANGES:
        rs = [r for r in rows() if lo <= r["num"] <= hi]
        out.append({"from": lo, "to": hi, "label": label, "rows": len(rs),
                    "new": sum(1 for r in rs if r["verdict"] == "new"),
                    "integrated": sum(1 for r in rs if r["verdict"] == "integrated")})
    return out


def status() -> Dict[str, Any]:
    """Honest counts against the manifest on disk (never optimistic)."""
    manifest = _load(SPECS_FILE, [])
    known = {str(s.get("slug", "")).lower() for s in manifest if isinstance(s, dict)}
    rs = rows()
    new = new_rows()
    return {
        "list": LIST_ID,
        "rows": len(rs),
        "github_ok": sum(1 for r in rs if r["github_status"] == "ok"),
        "already_integrated": len(integrated_rows()),
        "new": len(new),
        "missing_upstream": sum(1 for r in rs if r["verdict"] == "missing"),
        "renamed_upstream": sum(1 for r in rs if r["renamed"]),
        "alias_resolved": sum(1 for r in rs if r.get("resolution") == "owner-typo-alias"),
        "listed_404_resolved": sum(1 for r in rs if r.get("listed_status") == "not-found"
                                   and r["github_status"] == "ok"),
        "new_in_manifest": sum(1 for r in new if r["canonical"].lower() in known),
        "new_missing_from_manifest": sum(1 for r in new
                                         if r["canonical"].lower() not in known),
        "new_license_file_proven": sum(1 for r in new
                                       if r.get("license_source") == "file"),
        "license_verified_but_not_file": sum(1 for r in new if r.get("license_verified")
                                             and r.get("license_source") != "file"),
    }


def missing() -> List[Dict[str, Any]]:
    """New rows whose repo is not in the manifest yet."""
    manifest = _load(SPECS_FILE, [])
    known = {str(s.get("slug", "")).lower() for s in manifest if isinstance(s, dict)}
    return [r for r in new_rows() if r["canonical"].lower() not in known]


def tool_user_batch_141_160(action: str = "status", num: int = 0,
                             **_: Any) -> Dict[str, Any]:
    """Registry entry: status | sections | new | integrated | missing | aliases | licence."""
    act = str(action or "status").strip().lower()
    if act == "sections":
        return {"ok": True, "sections": sections()}
    if act == "new":
        rows_ = new_rows()
        return {"ok": True, "count": len(rows_), "rows": rows_[:200]}
    if act == "integrated":
        rows_ = integrated_rows()
        return {"ok": True, "count": len(rows_), "rows": rows_[:200]}
    if act == "missing":
        rows_ = missing()
        return {"ok": True, "count": len(rows_), "rows": rows_[:200]}
    if act == "aliases":
        rows_ = alias_rows()
        return {"ok": True, "count": len(rows_), "rows": rows_[:200]}
    if act == "licence":
        return {"ok": True, "num": int(num or 0), **licence(int(num or 0))}
    return {"ok": True, **status()}


__all__ = ["EXPECTED_COUNT", "LIST_ID", "SECTION_RANGES", "load_list", "rows",
           "repo_rows", "new_rows", "integrated_rows", "alias_rows", "by_num",
           "by_slug", "licence", "sections", "status", "missing",
           "tool_user_batch_141_160"]
