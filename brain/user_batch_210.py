"""Hassan's tenth repo list (#1-#210, 2026-12-16) — agent frameworks, browser /
desktop / mobile GUI agents, MCP, media & document AI, coding agents, office &
creative tooling, research & crawling, comms & support, business ops, data & BI,
workflow engines, IoT/robotics/photos, memory & guardrails & observability,
benchmarks, and learning material.

Exact, never renumbered.  Source of truth:

    brain/data/empire_user_list_210.txt        num|owner/repo

Three facts this module refuses to hide:

1. Every row was checked against the live GitHub API
   (`scripts/verify_lesson_210_urls.py` -> `empire_batch_210_url_check.json`):
   210/210 exist, 19 of them only under a new owner/name (rename).
2. 192 of the 210 repositories were already integrated by earlier lists
   (`sunucu` verified in `empire_batch_210_status.json`).  They are *never*
   re-integrated; this module reports them as `integrated` with a pointer to the
   module that owns them.
3. 18 rows are genuinely new.  They are seeded with a file-proven licence
   (`empire_batch_210_licenses.json`, 16/18 read from the real LICENSE file,
   2 honest `api-metadata`) and a clean-room adapter — no upstream code copied.

Public API:
    rows() / repo_rows() / new_rows() / integrated_rows()
    by_num() / by_slug() / sections() / status() / missing()
    licence(num) / tool_user_batch_210()
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[1]
LIST_FILE = ROOT / "brain" / "data" / "empire_user_list_210.txt"
STATUS_FILE = ROOT / "brain" / "data" / "empire_batch_210_status.json"
LICENCE_FILE = ROOT / "brain" / "data" / "empire_batch_210_licenses.json"
SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"

EXPECTED_COUNT = 210
LIST_ID = "210"

# (from, to, label) — the sections Hassan pasted, in his order.
SECTION_RANGES = (
    (1, 31, "agent frameworks & runtimes"),
    (32, 49, "computer-use / MCP"),
    (50, 66, "media, vision & document AI"),
    (67, 75, "coding agents & CLI"),
    (76, 93, "office, web & creative"),
    (94, 106, "research, crawl & translate"),
    (107, 117, "comms, voice & support"),
    (118, 132, "business ops & finance"),
    (133, 149, "data, BI & analytics"),
    (150, 161, "workflow & orchestration"),
    (162, 168, "IoT, robotics & photos"),
    (169, 192, "memory, guardrails, observability"),
    (193, 198, "benchmarks"),
    (199, 210, "learning, awesome & cookbooks"),
)


def _load(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def load_list() -> List[Dict[str, Any]]:
    """Rows exactly as Hassan pasted them (num + slug)."""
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
    """Per-row verdicts.  Accepts the list shape this batch writes (and a dict
    shape, so a future refactor cannot silently blank the tracker)."""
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
            "renamed": bool(st.get("renamed")),
            "domain": st.get("domain", ""),
            "programme_slug": st.get("programme_slug", ""),
            "module": st.get("module", ""),
            "size_kb": st.get("size_kb", 0),
            "archived": bool(st.get("archived")),
            "description": st.get("description", ""),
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
    """Rows with a verified upstream repo (all of them, in this list)."""
    return [r for r in rows() if r["github_status"] == "ok"]


def new_rows() -> List[Dict[str, Any]]:
    """Rows this batch owns (not present in any earlier list)."""
    return [r for r in rows() if r["verdict"] == "new"]


def integrated_rows() -> List[Dict[str, Any]]:
    """Rows an earlier list already owns — reported, never re-integrated."""
    return [r for r in rows() if r["verdict"] == "integrated"]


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
        "new_in_manifest": sum(1 for r in new if r["canonical"].lower() in known),
        "new_missing_from_manifest": sum(1 for r in new
                                         if r["canonical"].lower() not in known),
        "new_license_file_proven": sum(1 for r in new
                                       if r.get("license_source") == "file"),
    }


def missing() -> List[Dict[str, Any]]:
    """New rows whose repo is not in the manifest yet."""
    manifest = _load(SPECS_FILE, [])
    known = {str(s.get("slug", "")).lower() for s in manifest if isinstance(s, dict)}
    return [r for r in new_rows() if r["canonical"].lower() not in known]


def tool_user_batch_210(action: str = "status", num: int = 0, **_: Any) -> Dict[str, Any]:
    """Registry entry: status | sections | new | integrated | missing | licence."""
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
    if act == "licence":
        return {"ok": True, "num": int(num or 0), **licence(int(num or 0))}
    return {"ok": True, **status()}


__all__ = ["EXPECTED_COUNT", "LIST_ID", "SECTION_RANGES", "load_list", "rows",
           "repo_rows", "new_rows", "integrated_rows", "by_num", "by_slug",
           "licence", "sections", "status", "missing", "tool_user_batch_210"]
