"""Hassan's list #500d19 (500 rows, pasted 2026-12-19) — agent/skills/tooling batch.

Source of truth: `brain/data/empire_user_list_500d19.txt`
(`num|owner/repo[|flag]`).  Every row is a direct repository link;
`scripts/verify_lesson_500d19_urls.py` proves which ones exist (renamed repos
are found by name search, never guessed).

Public API: rows() / repo_rows() / by_slug() / status() / missing() / validate()
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[1]
LIST_FILE = ROOT / "brain" / "data" / "empire_user_list_500d19.txt"
SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"

EXPECTED_COUNT = 500
LIST_ID = "500d19"

SECTION_RANGES = (
    (1, 10, "agent-sdk"),
    (11, 20, "mcp-server"),
    (21, 30, "agent-sdk"),
    (31, 40, "browser-automation"),
    (41, 50, "agent-sdk"),
    (51, 60, "security-ops"),
    (61, 70, "agent-sdk"),
    (71, 80, "agent-sdk"),
    (81, 90, "agent-sdk"),
    (91, 100, "agent-sdk"),
    (101, 110, "agent-sdk"),
    (111, 120, "data-platform"),
    (121, 130, "learning-science"),
    (131, 140, "agent-sdk"),
    (141, 150, "agent-sdk"),
    (151, 160, "agent-sdk"),
    (161, 170, "agent-sdk"),
    (171, 180, "mcp-server"),
    (181, 190, "browser-automation"),
    (191, 200, "agent-sdk"),
    (201, 210, "agent-sdk"),
    (211, 220, "agent-sdk"),
    (221, 230, "security-ops"),
    (231, 240, "agent-sdk"),
    (241, 250, "agent-sdk"),
    (251, 260, "agent-sdk"),
    (261, 270, "agent-sdk"),
    (271, 280, "video"),
    (281, 290, "web-framework"),
    (291, 300, "agent-sdk"),
    (301, 310, "agent-sdk"),
    (311, 320, "agent-sdk"),
    (321, 330, "agent-sdk"),
    (331, 340, "browser-automation"),
    (341, 350, "agent-sdk"),
    (351, 360, "dataviz"),
    (361, 370, "messaging"),
    (371, 380, "terminal-shell"),
    (381, 390, "data-platform"),
    (391, 400, "agent-sdk"),
    (401, 410, "agent-sdk"),
    (411, 420, "security-ops"),
    (421, 430, "e-commerce"),
    (431, 440, "agent-sdk"),
    (441, 450, "agent-sdk"),
    (451, 460, "sandbox-runtime"),
    (461, 470, "agent-sdk"),
    (471, 480, "agent-sdk"),
    (481, 490, "agent-sdk"),
    (491, 500, "agent-sdk"),
)


def domain_for(num: int) -> str:
    for start, end, domain in SECTION_RANGES:
        if start <= num <= end:
            return domain
    return "general"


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
            "num": num, "slug": slug if is_repo else "", "slug_lower": slug.lower() if is_repo else "",
            "name": name, "flag": flag, "is_repo": is_repo, "domain": domain_for(num),
            "url": ("https://github.com/" + slug) if is_repo else "",
            "source": "user list 500d19 (2026-12-19)",
        })
    rows.sort(key=lambda r: r["num"])
    return rows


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
        if module is not None and in_manifest:
            state = "integrated-full"
        elif in_canon:
            state = "canonical-pending"
        elif in_manifest:
            state = "manifest-only"
        else:
            state = "new"
        out.append({**row, "state": state, "in_canon": in_canon, "in_manifest": in_manifest,
                    "module_exists": module is not None,
                    "module": str(module.relative_to(ROOT)) if module else "",
                    "license": str(manifest.get(slug, {}).get("license", "unverified"))})
    return out


def status() -> Dict[str, Any]:
    report = overlap_report()
    counts: Dict[str, int] = {}
    for row in report:
        counts[row["state"]] = counts.get(row["state"], 0) + 1
    return {"list": LIST_ID, "rows": len(report), "expected": EXPECTED_COUNT,
            "states": counts, "repo_rows": len(repo_rows()),
            "fully_integrated": counts.get("integrated-full", 0),
            "still_missing": sum(1 for r in report if r["state"] in ("new", "canonical-pending"))}


def missing() -> List[Dict[str, Any]]:
    return [r for r in overlap_report() if r["state"] in ("new", "canonical-pending")]


def tool_user_batch_500d19(op: str = "status", limit: int = 40) -> Dict[str, Any]:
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
           "status", "missing", "validate", "domain_for", "tool_user_batch_500d19",
           "EXPECTED_COUNT", "LIST_ID"]
