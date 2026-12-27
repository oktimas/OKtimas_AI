"""Hassan's seventh repo list (#1-#650, 2026-12-10) — exact, never renumbered.

Source of truth:

    brain/data/empire_user_list_650.txt      num|owner/repo[|flag]

Flags: `q` = the user wrote "check karo" (URL/owner must be verified before the
slug is trusted).  Rows keep their number forever so the list can never be
renumbered and no repo is silently dropped.

Overlap policy: the programme already contains the 550 anchor and every earlier
approved batch (#547, #760, #905, #948).  A repo that is already canonical is
never integrated twice — `overlap_report()` says exactly which rows are new and
which are already covered, checked against real files on disk.

Public API:
    rows() / repo_rows() / by_num() / by_slug() / sections()
    overlap_report() / status() / missing() / validate() / tool_user_batch_650()
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[1]
LIST_FILE = ROOT / "brain" / "data" / "empire_user_list_650.txt"
SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"

EXPECTED_COUNT = 650
LIST_ID = "650"

# Domain per numbered section of the user's seventh list.  Ranges are inclusive
# and cover 1..650; anything outside a range falls back to "general".
SECTION_RANGES = (
    (1, 50, "optimization"),
    (51, 70, "rust-ecosystem"),
    (71, 100, "go-ecosystem"),
    (101, 150, "js-toolchain"),
    (151, 175, "secrets-privacy"),
    (176, 200, "social-frontends"),
    (201, 220, "vpn-tunnel"),
    (221, 250, "network-privacy"),
    (251, 300, "game-engine"),
    (301, 327, "music-programming"),
    (328, 350, "daw-audio"),
    (351, 400, "ui-components"),
    (401, 415, "math-symbolic"),
    (416, 450, "astro-science"),
    (451, 485, "data-viz"),
    (486, 500, "diagramming"),
    (501, 550, "fintech"),
    (551, 575, "travel-sports"),
    (576, 600, "translation-speech"),
    (601, 620, "civic-tech"),
    (621, 650, "data-platform"),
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
    section = ""
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("#"):
            m = re.match(r"#\s*-+\s*(\d+)\s*-\s*(\d+)\s*(.*?)\s*-*$", line)
            if m:
                section = m.group(3).strip(" -\t") or section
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
            "num": num,
            "slug": slug if is_repo else "",
            "slug_lower": slug.lower() if is_repo else "",
            "name": name,
            "flag": flag,
            "is_repo": is_repo,
            "domain": domain_for(num),
            "section": section,
            "url": ("https://github.com/" + slug) if is_repo else "",
            "source": "user list 650 (2026-12-10)",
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
    """Rows that name an open-source GitHub repo (flags q included)."""
    return [r for r in rows() if r["is_repo"]]


def by_num() -> Dict[int, Dict[str, Any]]:
    return {r["num"]: r for r in rows()}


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
    """Same identifier rule as brain.empire_repos.slug_of."""
    ident = re.sub(r"[^a-z0-9]+", "_", slug.lower()).strip("_")[:60]
    return ("r" + ident) if (not ident or ident[0].isdigit()) else ident


def validate() -> List[str]:
    """Numbering gaps/duplicates and empty-slug sanity.  Empty list = clean."""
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


def _clone_dirs() -> set:
    names = set()
    for rel in ("repos", "external", "_vendor", "vendor"):
        base = ROOT / rel
        if not base.is_dir():
            continue
        for child in base.iterdir():
            if child.is_dir():
                names.add(child.name.lower().replace("__", "/"))
    for drive in ("F:/OKTIMAS_REPOS", "D:/OKTIMAS_REPOS"):
        base = Path(drive)
        if not base.is_dir():
            continue
        for child in base.iterdir():
            if child.is_dir():
                names.add(child.name.lower().replace("__", "/"))
    return names


def overlap_report() -> List[Dict[str, Any]]:
    canon = _canonical()
    manifest = _manifest_rows()
    modules = _module_files()
    clones = _clone_dirs()
    out: List[Dict[str, Any]] = []
    for row in rows():
        slug = row["slug_lower"]
        if not row["is_repo"]:
            out.append({**row, "state": "not-a-repo", "in_canon": False,
                        "in_manifest": False, "module_exists": False, "module": "",
                        "cloned": False})
            continue
        ident = module_id(row["slug"])
        module = modules.get(ident)
        in_manifest = slug in manifest
        in_canon = slug in canon
        cloned = slug in clones or slug.replace("/", "__") in clones
        if module is not None and in_manifest:
            state = "integrated-full"
        elif in_canon and not in_manifest:
            state = "canonical-pending"
        elif in_manifest:
            state = "manifest-only"
        elif cloned:
            state = "cloned-only"
        else:
            state = "new"
        out.append({
            **row,
            "state": state,
            "in_canon": in_canon,
            "in_manifest": in_manifest,
            "module_exists": module is not None,
            "module": str(module.relative_to(ROOT)) if module else "",
            "cloned": cloned,
            "domain_manifest": str(manifest.get(slug, {}).get("domain", "")),
            "license": str(manifest.get(slug, {}).get("license", "unverified")),
        })
    return out


def status() -> Dict[str, Any]:
    report = overlap_report()
    counts: Dict[str, int] = {}
    for row in report:
        counts[row["state"]] = counts.get(row["state"], 0) + 1
    return {"list": LIST_ID, "rows": len(report), "expected": EXPECTED_COUNT,
            "states": counts,
            "repo_rows": len(repo_rows()),
            "already_in_programme": sum(1 for r in report if r.get("in_canon")),
            "fully_integrated": counts.get("integrated-full", 0),
            "still_missing": sum(1 for r in report if r["state"] in ("new", "canonical-pending")),
            "needs_url_check": sum(1 for r in repo_rows() if r["flag"] == "q")}


def missing() -> List[Dict[str, Any]]:
    return [r for r in overlap_report() if r["state"] in ("new", "canonical-pending")]


def tool_user_batch_650(op: str = "status", limit: int = 40) -> Dict[str, Any]:
    """Agent-facing tracker for the 650 list (status | audit | list | missing | validate)."""
    mode = str(op or "status").strip().lower()
    rows_all = rows()
    limit = max(1, min(int(limit or 40), len(rows_all) or 1))
    if mode in ("status", "counts"):
        return {"ok": True, **status()}
    if mode in ("validate", "check"):
        problems = validate()
        return {"ok": not problems, "problems": problems, "rows": len(rows_all)}
    if mode in ("audit", "overlap"):
        report = overlap_report()
        return {"ok": True, "rows": len(report), "report": report[:limit],
                "note": "states: integrated-full | canonical-pending | manifest-only | cloned-only | new | not-a-repo"}
    if mode in ("list", "rows", "all"):
        return {"ok": True, "total": len(rows_all), "rows": rows_all[:limit]}
    if mode in ("missing", "todo", "queue"):
        todo = missing()
        return {"ok": True, "total": len(todo), "rows": todo[:limit]}
    if mode in ("sections", "domains"):
        return {"ok": True, "sections": sections()}
    return {"ok": False, "error": "op: status | audit | list | missing | sections | validate"}


__all__ = ["rows", "repo_rows", "by_num", "by_slug", "sections", "module_id",
           "overlap_report", "status", "missing", "validate", "domain_for",
           "tool_user_batch_650", "EXPECTED_COUNT", "LIST_ID"]
