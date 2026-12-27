"""Hassan's list #500d20 (500 rows, pasted 2026-12-19) — agent/skills/MCP/tooling batch.

Source of truth: `brain/data/empire_user_list_500d20.txt` (`num|owner/repo[|flag]`).
Raw links (exact order): `data/galaxy_w2/urls.txt`.  Every row was checked live
against GitHub on 2026-12-20: 500/500 verified, 0 missing.
Licences: `brain/data/empire_lesson_500d20_licenses.json` (SPDX -> raw LICENSE ->
unverified; nothing guessed).
Metadata + per-row evidence: `brain/data/empire_lesson_500d20_resolution.json`.

Public API: rows() / repo_rows() / by_slug() / status() / missing() / validate()
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[1]
LIST_FILE = ROOT / "brain" / "data" / "empire_user_list_500d20.txt"
SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
RESOLUTION_FILE = ROOT / "brain" / "data" / "empire_lesson_500d20_resolution.json"

EXPECTED_COUNT = 500
LIST_ID = "500d20"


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
        parts = [p.strip() for p in line.split("|")]
        if len(parts) < 2:
            continue
        try:
            num = int(parts[0])
        except ValueError:
            continue
        slug = parts[1]
        flag = parts[2].lower() if len(parts) > 2 else ""
        is_repo = bool(slug) and slug != "-" and "/" in slug and flag != "x"
        name = slug.split("/", 1)[1] if "/" in slug else slug
        rows.append({
            "num": num, "slug": slug if is_repo else "",
            "slug_lower": slug.lower() if is_repo else "",
            "name": name, "flag": flag, "is_repo": is_repo,
            "domain": domain_for(num),
            "url": ("https://github.com/" + slug) if is_repo else "",
            "source": "user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)",
        })
    rows.sort(key=lambda r: r["num"])
    return rows


def domain_for(num: int) -> str:
    try:
        from brain import lesson_500d20_specs as _specs
        pair = _specs.SPECS.get(int(num))
        if pair:
            return pair[0]
    except Exception:
        pass
    return "general"


_ROWS: List[Dict[str, Any]] | None = None


def rows() -> List[Dict[str, Any]]:
    global _ROWS
    if _ROWS is None:
        _ROWS = _parse(LIST_FILE)
    return _ROWS


def repo_rows() -> List[Dict[str, Any]]:
    return [r for r in rows() if r["is_repo"]]


def by_slug() -> Dict[str, Dict[str, Any]]:
    out: Dict[str, Dict[str, Any]] = {}
    for r in repo_rows():
        out.setdefault(r["slug_lower"], r)
    return out


def sections() -> Dict[str, int]:
    out: Dict[str, int] = {}
    for r in rows():
        out[r["domain"]] = out.get(r["domain"], 0) + 1
    return out


def module_id(slug: str) -> str:
    ident = re.sub(r"[^a-z0-9]+", "_", slug.lower()).strip("_")[:60]
    return ("r" + ident) if (not ident or ident[0].isdigit()) else ident


def validate() -> List[str]:
    problems: List[str] = []
    nums = [r["num"] for r in rows()]
    if len(nums) != EXPECTED_COUNT:
        problems.append("row count %d != expected %d" % (len(nums), EXPECTED_COUNT))
    missing = sorted(set(range(1, EXPECTED_COUNT + 1)) - set(nums))
    if missing:
        problems.append("missing numbers: %s" % missing[:20])
    dupes = sorted({n for n in nums if nums.count(n) > 1})
    if dupes:
        problems.append("duplicate numbers: %s" % dupes[:20])
    return problems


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
        for path in base.glob("empire_*_integration.py"):
            out.setdefault(path.name[len("empire_"):-len("_integration.py")], path)
    return out


def overlap_report() -> List[Dict[str, Any]]:
    canon, manifest, modules = _canonical(), _manifest_rows(), _module_files()
    out = []
    for row in rows():
        if not row["is_repo"]:
            out.append({**row, "state": "not-a-repo", "in_canon": False,
                        "in_manifest": False, "module_exists": False})
            continue
        slug = row["slug_lower"]
        module = modules.get(module_id(row["slug"]))
        in_manifest, in_canon = slug in manifest, slug in canon
        mrow = manifest.get(slug, {})
        if mrow.get("list_id") == LIST_ID and module is not None:
            state = "integrated-full"
        elif in_manifest and in_canon:
            state = "owned-earlier" if module is not None else "owned-earlier-pending"
        elif in_manifest:
            state = "owned-earlier"
        elif in_canon:
            state = "canonical-pending"
        else:
            state = "new"
        out.append({**row, "state": state, "in_canon": in_canon,
                    "in_manifest": in_manifest, "module_exists": module is not None,
                    "module": str(module.relative_to(ROOT)) if module else "",
                    "owner_list": str(mrow.get("list_id", "")),
                    "license": str(mrow.get("license", "unverified"))})
    return out


def status() -> Dict[str, Any]:
    report = overlap_report()
    counts: Dict[str, int] = {}
    for row in report:
        counts[row["state"]] = counts.get(row["state"], 0) + 1
    return {"list": LIST_ID, "rows": len(report), "expected": EXPECTED_COUNT,
            "states": counts, "repo_rows": len(repo_rows()),
            "fully_integrated": counts.get("integrated-full", 0),
            "owned_earlier": counts.get("owned-earlier", 0) + counts.get("owned-earlier-pending", 0),
            "still_missing": sum(1 for r in report if r["state"] in ("new", "canonical-pending"))}


def missing() -> List[Dict[str, Any]]:
    return [r for r in overlap_report() if r["state"] in ("new", "canonical-pending")]


def tool_user_batch_500d20(op: str = "status", limit: int = 40) -> Dict[str, Any]:
    mode = str(op or "status").strip().lower()
    if mode in ("status", "counts"):
        return {"ok": True, **status()}
    if mode in ("validate", "check"):
        return {"ok": not validate(), "problems": validate(), "rows": len(rows())}
    if mode in ("audit", "overlap"):
        return {"ok": True, "rows": len(rows()), "report": overlap_report()[:limit]}
    if mode in ("missing", "todo"):
        todo = missing()
        return {"ok": True, "total": len(todo), "rows": todo[:limit]}
    if mode in ("list", "rows"):
        return {"ok": True, "total": len(rows()), "rows": rows()[:limit]}
    if mode in ("sections", "domains"):
        return {"ok": True, "sections": sections()}
    return {"ok": False, "error": "op: status | audit | missing | list | sections | validate"}


__all__ = ["rows", "repo_rows", "by_slug", "sections", "module_id", "overlap_report",
           "status", "missing", "validate", "domain_for", "tool_user_batch_500d20",
           "EXPECTED_COUNT", "LIST_ID"]
