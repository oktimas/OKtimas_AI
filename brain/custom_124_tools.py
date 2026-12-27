"""OKTIMAS Curated 124-Repo Studio & Agent Suite Integration.

Provides offline search, status, and path-safe file reading over the 122 unique
AI Agent, Video/VFX, Animation, 3D, Audio, Security, Design, and Skill repos
requested by Hassan Ali, plus status of matching installed Python libraries.
"""
from __future__ import annotations

import importlib
import json
import os
from typing import Any

_BRAIN_DIR = os.path.dirname(os.path.abspath(__file__))
_ROOT_DIR = os.path.dirname(_BRAIN_DIR)
MANIFEST_PATH = os.path.join(_BRAIN_DIR, "data", "custom_124_repos.json")

_PYTHON_LIBS = [
    ("numpy", "numpy"),
    ("scipy", "scipy"),
    ("numba", "numba"),
    ("pillow", "PIL"),
    ("opencv-python", "cv2"),
    ("faster-whisper", "faster_whisper"),
    ("langgraph", "langgraph"),
    ("playwright", "playwright"),
    ("reportlab", "reportlab"),
    ("pyloudnorm", "pyloudnorm"),
    ("pedalboard", "pedalboard"),
    ("librosa", "librosa"),
]


def _load_manifest() -> dict[str, Any]:
    if not os.path.isfile(MANIFEST_PATH):
        return {"repos": [], "counts": {}, "total_rows": 0, "unique_repos": 0}
    try:
        with open(MANIFEST_PATH, encoding="utf-8") as fh:
            data = json.load(fh)
        return data if isinstance(data, dict) else {"repos": []}
    except (OSError, ValueError):
        return {"repos": []}


def _installed_python_libs() -> dict[str, bool]:
    out = {}
    for label, mod_name in _PYTHON_LIBS:
        try:
            importlib.import_module(mod_name)
            out[label] = True
        except Exception:
            out[label] = False
    return out


def repo_suite_status() -> str:
    """Return a concise status report of the 124-repo suite and Python packages."""
    data = _load_manifest()
    repos = data.get("repos") or []
    if not repos:
        return "❌ Curated 124-repo manifest abhi nahi mila: " + MANIFEST_PATH

    counts = data.get("counts") or {}
    cats: dict[str, int] = {}
    for r in repos:
        c = str(r.get("category") or "Other")
        cats[c] = cats.get(c, 0) + 1

    libs = _installed_python_libs()
    libs_ok = [k for k, v in libs.items() if v]
    libs_miss = [k for k, v in libs.items() if not v]

    lines = [
        "📦 OKTIMAS 124-REPO STUDIO & AGENT SUITE",
        f"   Unique repos : {len(repos)} (from {data.get('total_rows', len(repos))} rows)",
        f"   Counts       : {counts}",
        f"   Disk used    : {data.get('total_mb', 0)} MB",
        f"   Categories   : {len(cats)} ({', '.join(f'{k}:{v}' for k, v in sorted(cats.items(), key=lambda x: -x[1])[:8])}...)",
        f"   Python libs  : {len(libs_ok)}/{len(libs)} active ({', '.join(libs_ok)})",
    ]
    if libs_miss:
        lines.append(f"   Missing libs : {', '.join(libs_miss)}")
    return "\n".join(lines)


def repo_suite_search(query: str = "", category: str = "", limit: int = 15) -> str:
    """Search the curated 124-repo suite offline by keyword or category."""
    data = _load_manifest()
    repos = data.get("repos") or []
    if not repos:
        return "❌ Curated 124-repo manifest nahi mila."

    try:
        limit = max(1, min(int(limit or 15), 50))
    except (TypeError, ValueError):
        limit = 15

    q = str(query or "").strip().lower()
    cat = str(category or "").strip().lower()

    hits = []
    for r in repos:
        if cat and cat not in str(r.get("category", "")).lower():
            continue
        blob = " ".join([
            str(r.get("name", "")),
            str(r.get("slug", "")),
            str(r.get("purpose", "")),
            str(r.get("category", "")),
        ]).lower()
        if q and q not in blob:
            continue
        hits.append(r)

    if not hits:
        return f"🔍 Query '{query}' / category '{category}' ke liye koi match nahi."

    lines = [f"🔍 Curated Repo Suite — {len(hits)} match(es) (showing {min(len(hits), limit)}):"]
    for r in hits[:limit]:
        st = r.get("status", "unknown")
        icon = "✅" if st in ("present", "cloned") else "⚠️"
        loc = r.get("local_path") or "(not on disk)"
        lines.append(
            f"  {icon} [{r.get('category')}] {r.get('name')} ({r.get('slug')})\n"
            f"      Purpose: {r.get('purpose')} | Path: {loc}"
        )
    return "\n".join(lines)


def _find_repo(repo_query: str) -> dict[str, Any] | None:
    q = str(repo_query or "").strip().lower()
    if not q:
        return None
    repos = _load_manifest().get("repos") or []
    for r in repos:
        if q in (str(r.get("slug", "")).lower(), str(r.get("name", "")).lower()):
            return r
    for r in repos:
        if q in str(r.get("slug", "")).lower() or q in str(r.get("name", "")).lower():
            return r
    return None


def repo_suite_read(repo: str = "", path: str = "README.md", max_chars: int = 4000) -> str:
    """Safely read a file from any cloned repo in the 124-repo suite."""
    rel = str(path or "README.md").strip().replace("\\", "/").lstrip("/")
    if not rel or ".." in rel.split("/"):
        return "❌ Invalid relative path."

    rec = _find_repo(repo)
    if not rec:
        return f"❌ Repo '{repo}' curated suite mein nahi mila."
    base = rec.get("local_path") or ""
    if not base or not os.path.isdir(base):
        return f"❌ Repo '{rec.get('slug')}' local disk par available nahi ({rec.get('status')})."

    real_base = os.path.realpath(base)
    candidate = os.path.realpath(os.path.join(real_base, *rel.split("/")))
    try:
        if os.path.commonpath([candidate, real_base]) != real_base:
            return "❌ Path traversal blocked."
    except ValueError:
        return "❌ Invalid path."

    if not os.path.isfile(candidate):
        # Fallback: case-insensitive README match at repo root
        if rel.lower() == "readme.md":
            for fn in os.listdir(real_base):
                if fn.lower().startswith("readme") and os.path.isfile(os.path.join(real_base, fn)):
                    candidate = os.path.join(real_base, fn)
                    break
            else:
                return f"❌ File '{rel}' not found in {rec.get('slug')}."
        else:
            return f"❌ File '{rel}' not found in {rec.get('slug')}."

    try:
        limit = max(200, min(int(max_chars or 4000), 16000))
    except (TypeError, ValueError):
        limit = 4000

    try:
        with open(candidate, encoding="utf-8", errors="replace") as fh:
            text = fh.read(limit + 1)
        truncated = len(text) > limit
        header = f"📄 {rec.get('slug')} :: {os.path.relpath(candidate, real_base)}\n{'─' * 50}\n"
        return header + text[:limit] + ("\n... [truncated]" if truncated else "")
    except OSError as exc:
        return f"❌ Read error: {exc}"


def custom_124_tools() -> dict[str, dict[str, Any]]:
    """Return registry specs for brain.tool_registry."""
    return {
        "repo_suite_status": {
            "func": repo_suite_status,
            "desc": "Status of OKTIMAS 124-repo AI/Video/VFX/Animation/Agent/Skill suite & Python libs.",
            "params": [],
        },
        "repo_suite_search": {
            "func": repo_suite_search,
            "desc": "Search the 122 unique curated GitHub repos locally by keyword or category.",
            "params": ["query", "category", "limit"],
        },
        "repo_suite_read": {
            "func": repo_suite_read,
            "desc": "Safely read README/SKILL/code files from any cloned repo in the 124-repo suite.",
            "params": ["repo", "path", "max_chars"],
        },
    }
