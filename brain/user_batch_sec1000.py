"""Hassan's twelfth repo list (#1-#1000, pasted 2026-12-13) — cybersecurity.

Recon and offensive tooling, network security monitoring, vulnerability and
compliance scanning, DFIR and malware analysis, reverse engineering, cloud and
Kubernetes security, AI/LLM security, and the awesome/cheat-sheet corpora.

Exact, never renumbered.

Source of truth:

    brain/data/empire_user_list_sec1000.txt      num|owner/repo[|flag]

Evidence files (nothing here is guessed):

    empire_batch_sec1000_url_check.json   GitHub /repos answer per row
    empire_batch_sec1000_aliases.json     proof for rows that 404'd as written
    empire_batch_sec1000_coverage.json    which rows were already integrated

So every row has exactly one of three outcomes:

    direct   — the slug as written exists
    alias    — the slug as written is gone, a verified successor repo exists
    none     — no upstream GitHub repo could be verified (reported, not invented)
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[1]
LIST_FILE = ROOT / "brain" / "data" / "empire_user_list_sec1000.txt"
CHECK_FILE = ROOT / "brain" / "data" / "empire_batch_sec1000_url_check.json"
ALIAS_FILE = ROOT / "brain" / "data" / "empire_batch_sec1000_aliases.json"
SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"

EXPECTED_COUNT = 1000
LIST_ID = "sec1000"


def load_list(path: Path | None = None) -> List[Dict[str, Any]]:
    """Parse the list file into rows (num, slug, flag). Never renumbers."""
    target = path or LIST_FILE
    rows: List[Dict[str, Any]] = []
    for raw in target.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split("|")]
        while len(parts) < 3:
            parts.append("")
        try:
            num = int(parts[0])
        except ValueError:
            continue
        rows.append({"num": num, "listed": parts[1], "flag": parts[2]})
    return rows


def _load_json(path: Path, key: str | None = None) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}
    return data.get(key, {}) if key else data


_CHECKS: dict | None = None
_ALIASES: dict | None = None


def _checks() -> dict:
    global _CHECKS
    if _CHECKS is None:
        _CHECKS = _load_json(CHECK_FILE, "rows")
    return _CHECKS


def _aliases() -> dict:
    global _ALIASES
    if _ALIASES is None:
        _ALIASES = _load_json(ALIAS_FILE, "rows")
    return _ALIASES


def resolution(num: int) -> Dict[str, Any]:
    """How one row resolves: direct | alias | none, plus upstream metadata."""
    chk = _checks().get(str(num)) or {}
    if chk.get("status") == "ok":
        return {"num": num, "how": "direct", "slug": chk.get("full_name") or chk.get("slug", ""),
                "license": chk.get("license", "NOASSERTION"),
                "size_kb": chk.get("size_kb", 0),
                "stars": chk.get("stars", 0),
                "archived": chk.get("archived", False),
                "language": chk.get("language", ""),
                "default_branch": chk.get("default_branch", "main"),
                "description": chk.get("description", "")}
    alias = _aliases().get(str(num)) or {}
    if alias.get("status") == "alias" and alias.get("full_name"):
        return {"num": num, "how": "alias", "slug": alias["full_name"],
                "license": alias.get("license", "NOASSERTION"),
                "size_kb": alias.get("size_kb", 0),
                "stars": alias.get("stars", 0),
                "archived": alias.get("archived", False),
                "language": alias.get("language", ""),
                "default_branch": "main",
                "listed_as": alias.get("slug", ""),
                "description": alias.get("description", "")}
    reason = alias.get("reason") or "404 on GitHub and no verified repo behind the row"
    return {"num": num, "how": "none", "slug": "", "reason": reason}


def rows() -> List[Dict[str, Any]]:
    """Every row, with its resolution attached (literal slug kept in `listed`)."""
    out = []
    for row in load_list():
        res = resolution(row["num"])
        merged = dict(row)
        merged.update({
            "how": res["how"],
            "slug": res["slug"],
            "license": res.get("license", ""),
            "size_kb": res.get("size_kb", 0),
            "stars": res.get("stars", 0),
            "archived": res.get("archived", False),
            "language": res.get("language", ""),
            "description": res.get("description", ""),
        })
        if res["how"] == "none":
            merged["reason"] = res["reason"]
        out.append(merged)
    return out


def repo_rows() -> List[Dict[str, Any]]:
    """Rows with a verified upstream repo (direct or alias)."""
    return [r for r in rows() if r["how"] in ("direct", "alias")]


def unresolved() -> List[Dict[str, Any]]:
    """Rows with no verifiable upstream repo — reported, never invented."""
    return [r for r in rows() if r["how"] == "none"]


def by_num() -> Dict[int, Dict[str, Any]]:
    return {r["num"]: r for r in rows()}


def by_slug() -> Dict[str, Dict[str, Any]]:
    out: Dict[str, Dict[str, Any]] = {}
    for r in repo_rows():
        out.setdefault(r["slug"].lower(), r)
    return out


def domain_for(num: int) -> str:
    """Curated domain for one row (generated by scripts/gen_lesson_sec1000_specs.py)."""
    try:
        from brain import lesson_sec1000_specs as curated
        spec = curated.SPECS.get(num)
        if spec:
            return spec[0]
    except Exception:
        pass
    return "general"


def status() -> Dict[str, Any]:
    """Honest counts against the manifest on disk."""
    try:
        manifest = json.loads(SPECS_FILE.read_text(encoding="utf-8"))
    except Exception:
        manifest = []
    known = {str(s.get("slug", "")).lower() for s in manifest if isinstance(s, dict)}
    rr = repo_rows()
    unique = {r["slug"].lower() for r in rr}
    return {
        "list": LIST_ID,
        "rows": len(rows()),
        "resolved_direct": sum(1 for r in rows() if r["how"] == "direct"),
        "resolved_alias": sum(1 for r in rows() if r["how"] == "alias"),
        "no_upstream": len(unresolved()),
        "repo_rows": len(rr),
        "unique_slugs": len(unique),
        "in_manifest": len([u for u in unique if u in known]),
        "missing_from_manifest": len([u for u in unique if u not in known]),
    }


def missing() -> List[Dict[str, Any]]:
    """Unique resolved rows whose repo is not in the manifest yet."""
    try:
        manifest = json.loads(SPECS_FILE.read_text(encoding="utf-8"))
    except Exception:
        manifest = []
    known = {str(s.get("slug", "")).lower() for s in manifest if isinstance(s, dict)}
    seen: set[str] = set()
    out = []
    for r in repo_rows():
        key = r["slug"].lower()
        if key in known or key in seen:
            continue
        seen.add(key)
        out.append(r)
    return out


def tool_user_batch_sec1000(action: str = "status", **kwargs: Any) -> Dict[str, Any]:
    """Registry entry: status | missing | unresolved | resolve."""
    act = str(action or "status").strip().lower()
    if act == "missing":
        rows_ = missing()
        return {"ok": True, "count": len(rows_), "rows": rows_[:200]}
    if act == "unresolved":
        rows_ = unresolved()
        return {"ok": True, "count": len(rows_), "rows": rows_[:200]}
    if act == "resolve":
        return {"ok": True, **resolution(int(kwargs.get("num") or 0))}
    return {"ok": True, **status()}


__all__ = ["EXPECTED_COUNT", "LIST_ID", "rows", "repo_rows", "unresolved", "by_num",
           "by_slug", "resolution", "domain_for", "status", "missing",
           "tool_user_batch_sec1000"]
