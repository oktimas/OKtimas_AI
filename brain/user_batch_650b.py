"""Hassan's sixth list (#1-#650, 2026-12-10) — SDK/UI/RAG/MCP/evals/docs batch.

Source of truth: `brain/data/empire_user_list_650b.txt` (`num|owner/repo[|flag]`).
This list is unusual: most rows point at `docs`, `examples` or `wiki` subpaths
that are not repositories.  `scripts/resolve_lesson_650b_urls.py` verifies each
row and records the resolved parent repo with evidence; this loader reports the
truth from disk (canon, manifest, modules, clones).

Flags: `q` user asked to check, `x` not a repo, `m` real project without a
public GitHub repository.

Public API: rows() / repo_rows() / by_slug() / status() / missing() / validate()
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[1]
LIST_FILE = ROOT / "brain" / "data" / "empire_user_list_650b.txt"
SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"

EXPECTED_COUNT = 650
LIST_ID = "650b"

SECTION_RANGES = (
    (1, 13, "agent-sdk"),
    (14, 23, "multi-agent"),
    (24, 50, "agent-sdk"),
    (51, 100, "mcp-server"),
    (101, 150, "rag-graph"),
    (151, 156, "benchmark"),
    (157, 165, "security-ops"),
    (166, 200, "benchmark"),
    (201, 235, "inference-serving"),
    (236, 250, "datasets"),
    (251, 300, "voice-stack"),
    (301, 340, "autonomy-stack"),
    (341, 350, "test-automation"),
    (351, 400, "workflow-orchestration"),
    (401, 415, "analytics"),
    (416, 450, "dataviz"),
    (451, 470, "self-hosting"),
    (471, 493, "observability"),
    (494, 500, "backup-storage"),
    (501, 516, "accounting"),
    (517, 525, "e-commerce"),
    (526, 535, "crm-helpdesk"),
    (536, 540, "scheduling"),
    (541, 550, "analytics"),
    (551, 565, "clinical-informatics"),
    (566, 580, "lms-platform"),
    (581, 600, "learning-science"),
    (601, 613, "vision-models"),
    (614, 620, "video"),
    (621, 632, "web-3d"),
    (633, 644, "robotics-middleware"),
    (645, 650, "iot-home"),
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
        listed = slug
        try:  # verified upstream renames (see brain/upstream_renames.py)
            from brain.upstream_renames import canonical as _canon_slug
            slug = _canon_slug(slug)
        except Exception:  # noqa: BLE001 - rename table is optional
            pass
        flag = parts[2].lower() if len(parts) > 2 else ""
        is_repo = bool(slug) and slug != "-" and "/" in slug and flag != "x"
        name = slug.split("/", 1)[1] if "/" in slug else slug
        rows.append({
            "num": num,
            "slug": slug if is_repo else "",
            "listed": listed,
            "slug_lower": slug.lower() if is_repo else "",
            "name": name,
            "flag": flag,
            "is_repo": is_repo,
            "domain": domain_for(num),
            "url": ("https://github.com/" + slug) if is_repo else "",
            "source": "user list 650b (2026-12-10)",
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
    canon = _canonical()
    manifest = _manifest_rows()
    modules = _module_files()
    out = []
    for row in rows():
        if not row["is_repo"]:
            out.append({**row, "state": "not-a-repo", "in_canon": False,
                        "in_manifest": False, "module_exists": False})
            continue
        slug = row["slug_lower"]
        module = modules.get(module_id(row["slug"]))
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
        out.append({**row, "state": state, "in_canon": in_canon,
                    "in_manifest": in_manifest, "module_exists": module is not None,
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


def tool_user_batch_650b(op: str = "status", limit: int = 40) -> Dict[str, Any]:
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
           "status", "missing", "validate", "domain_for", "tool_user_batch_650b",
           "EXPECTED_COUNT", "LIST_ID"]
