"""Verify every requested repo: cloned? integrated? missing?

Ye script sirf sach dikhata hai — koi repo "done" nahi kehta bina evidence ke.

Sources
    1. brain/data/ecosystem_manifest_1189.json   (latest exact list, 1,189)
    2. brain/data/empire_specs.json               (earlier lists, slugs)

Truth checks
    cloned      -> D:\\OKTIMAS_REPOS\\<owner>__<repo> directory exists
    integrated  -> manifest status == integrated (module/test evidence)
    gated       -> license/install gate record exists
    missing     -> not cloned AND not integrated AND not gated

Outputs
    brain/data/repo_verification.json
    docs/REPO_VERIFICATION.md
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any, Dict, List, Set

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "brain" / "data"
MANIFEST = DATA / "ecosystem_manifest_1189.json"
MANIFEST_600 = DATA / "ecosystem_manifest_600.json"
SPECS = DATA / "empire_specs.json"
GATES = DATA / "ecosystem_license_blocked.json"
OUT_JSON = DATA / "repo_verification.json"
OUT_MD = BASE / "docs" / "REPO_VERIFICATION.md"
CLONE_ROOT = Path(os.getenv("OKTIMAS_REPO_ROOT", r"D:\OKTIMAS_REPOS"))
SCAN_DIRS = ["brain", "tools", "integrations", "tests", "scripts"]
URL_RE = re.compile(r"github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)", re.IGNORECASE)
STRONG_RE = re.compile(
    r"^(brain/(?:[^/]*(?:integration|layer|_kit|_tool|bridge)[^/]*\.py|repo\d+_[^/]*\.py))"
    r"|^(integrations/)|^(tests/test_repo)"
)
WEAK_RE = re.compile(r"^(brain/data/)|^(brain/wave_repos)|^(brain/empire_repo_manifest)|"
                     r"^(brain/all_requested_repos)|^(tools/wave\d+_registry)")


def evidence_index() -> Dict[str, List[str]]:
    """slug(casefold) -> strong evidence files (chunked, hydration-safe)."""
    found: Dict[str, List[str]] = {}
    for dirname in SCAN_DIRS:
        root = BASE / dirname
        if not root.is_dir():
            continue
        for path in root.rglob("*"):
            if not path.is_file() or path.suffix.lower() not in {
                    ".py", ".md", ".json", ".txt", ".toml", ".cfg", ".yaml", ".yml"}:
                continue
            if "__pycache__" in path.parts or "node_modules" in path.parts:
                continue
            try:
                size = path.stat().st_size
                if size > 2_000_000:
                    continue
                attrs = getattr(path.stat(), "st_file_attributes", 0)
                if attrs & 0x00001000 or attrs & 0x00400000:
                    continue
                text = path.read_text(encoding="utf-8", errors="ignore")
            except (OSError, MemoryError):
                continue
            if "github.com" not in text:
                continue
            rel = str(path.relative_to(BASE)).replace("\\", "/")
            if not STRONG_RE.match(rel) or WEAK_RE.match(rel):
                continue
            for match in URL_RE.finditer(text):
                slug = f"{match.group(1)}/{match.group(2)}".casefold()
                bucket = found.setdefault(slug, [])
                if len(bucket) < 8 and rel not in bucket:
                    bucket.append(rel)
    return found


def norm(slug: str) -> str:
    return slug.strip().strip("/").casefold().removesuffix(".git")


def clone_dir_names() -> Dict[str, str]:
    """map normalized slug -> actual directory name for every clone."""
    out: Dict[str, str] = {}
    if not CLONE_ROOT.is_dir():
        return out
    for entry in CLONE_ROOT.iterdir():
        if not entry.is_dir():
            continue
        name = entry.name.replace("__", "/", 1)
        if "/" in name:
            out[norm(name)] = entry.name
    return out


def _manifest_rows(path: Path, source: str) -> List[Dict[str, Any]]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        rows = list(data.get("repos", []))
        for row in rows:
            row.setdefault("source", source)
        return rows
    except Exception:
        return []


def load_manifest() -> List[Dict[str, Any]]:
    """All explicit user lists: the 1,189 list + the 600 list (+ future ones)."""
    rows = _manifest_rows(MANIFEST, "1189-list")
    rows += _manifest_rows(MANIFEST_600, "600-list")
    return rows


def load_specs() -> List[Dict[str, Any]]:
    try:
        data = json.loads(SPECS.read_text(encoding="utf-8"))
        if isinstance(data, list):
            return [r for r in data if isinstance(r, dict) and r.get("slug")]
    except Exception:
        pass
    return []


def load_gates() -> Set[str]:
    out: Set[str] = set()
    try:
        data = json.loads(GATES.read_text(encoding="utf-8"))
        for key in ("blocked", "install_blocked"):
            for row in data.get(key, []) or []:
                if row.get("slug"):
                    out.add(norm(row["slug"]))
    except Exception:
        pass
    return out


def verify() -> Dict[str, Any]:
    repos = load_manifest()
    cloned = clone_dir_names()
    gates = load_gates()
    evidence = evidence_index()
    seen: Set[str] = set()
    rows: List[Dict[str, Any]] = []
    for row in repos:
        slug = row.get("slug", "")
        key = norm(slug)
        if not key or key in seen:
            continue
        seen.add(key)
        is_cloned = key in cloned
        status = row.get("status", "unknown")
        files = evidence.get(key, [])
        rows.append({
            "num": row.get("num"),
            "name": row.get("name", ""),
            "slug": slug,
            "source": row.get("source", "?"),
            "cloned": is_cloned,
            "clone_dir": cloned.get(key, ""),
            "integrated": status == "integrated" or bool(files),
            "status": status,
            "evidence": files,
            "gated": key in gates,
        })
    # earlier-list slugs that are not in the latest manifest
    extras: List[Dict[str, Any]] = []
    for spec in load_specs():
        key = norm(spec["slug"])
        if not key or key in seen:
            continue
        seen.add(key)
        files = evidence.get(key, [])
        extras.append({
            "num": None,
            "name": spec.get("name", ""),
            "slug": spec["slug"],
            "cloned": key in cloned,
            "clone_dir": cloned.get(key, ""),
            "integrated": bool(files),
            "status": "previous-list",
            "evidence": files,
            "gated": key in gates,
        })
    rows.extend(extras)
    missing = [r for r in rows if not r["cloned"] and not r["integrated"] and not r["gated"]]
    summary = {
        "total": len(rows),
        "list_1189": sum(1 for r in rows if r.get("source") == "1189-list"),
        "list_600": sum(1 for r in rows if r.get("source") == "600-list"),
        "previous_list_extras": len(extras),
        "cloned": sum(1 for r in rows if r["cloned"]),
        "integrated": sum(1 for r in rows if r["integrated"]),
        "cloned_and_integrated": sum(1 for r in rows if r["cloned"] and r["integrated"]),
        "gated": sum(1 for r in rows if r["gated"]),
        "missing": len(missing),
        "clone_root": str(CLONE_ROOT),
        "clone_root_exists": CLONE_ROOT.is_dir(),
    }
    return {"summary": summary, "missing": missing, "repos": rows}


def write_outputs(result: Dict[str, Any]) -> None:
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    s = result["summary"]
    missing = result["missing"]
    lines = [
        "# OKTIMAS — Repo Verification (all requested lists)",
        "",
        f"Clone root: `{s['clone_root']}` (exists: {s['clone_root_exists']})",
        "",
        "## Truth summary",
        "",
        f"- 1,189-list repos: **{s.get('list_1189', '?')}**",
        f"- 600-list repos: **{s.get('list_600', '?')}**",
        f"- Earlier-list extras merged for verification: **{s['previous_list_extras']}**",
        f"- Total tracked: **{s['total']}**",
        f"- Cloned on disk: **{s['cloned']}**",
        f"- Integrated (module/test evidence): **{s['integrated']}**",
        f"- Cloned **and** integrated: **{s['cloned_and_integrated']}**",
        f"- License/install gated (not copyable/installable): **{s['gated']}**",
        f"- **Missing (not cloned, not integrated, not gated): {s['missing']}**",
        "",
        "## Missing list (first 300, exact order)",
        "",
        "| # | Name | Slug |",
        "|---|------|------|",
    ]
    for row in missing[:300]:
        num = row["num"] if row["num"] is not None else "prev"
        lines.append(f"| {num} | {row['name']} | {row['slug']} |")
    if len(missing) > 300:
        lines.append(f"| … | +{len(missing) - 300} more | see repo_verification.json |")
    lines += ["", "_Cloned = directory exists on disk. Integrated = code/test evidence. "
              "Nothing is claimed done without evidence._", ""]
    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    result = verify()
    write_outputs(result)
    print(json.dumps(result["summary"], ensure_ascii=False, indent=1))
