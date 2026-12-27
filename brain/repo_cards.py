# -*- coding: utf-8 -*-
"""Native repo-card registry for every repo Hassan has given.

Kyun: 6,826 repos hain — har ek ke liye alag module likhna maintainable nahi.
Is liye ek **verified facts registry** hai jise agent tools se padh sakta hai.

Design
  * facts are scanned from the clone on disk (or marked `present: False`)
  * `brain/data/repo_cards.json` = one record per repo (sha-stable, diffable)
  * tools: `repo_card_<slug>` (one per repo), `repo_cards_status`, `repo_cards_route`

Honesty rules
  * `present` only True when the clone directory really exists
  * licence aaya to `license.spdx` + `license.file`; warna `unknown`
  * entry points sirf detected manifests; koi invented capability nahi
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
CARDS_FILE = DATA / "repo_cards.json"

_CACHE: Optional[Dict[str, Dict[str, Any]]] = None

MANIFESTS = [
    ("pyproject.toml", "python"), ("setup.py", "python"), ("setup.cfg", "python"),
    ("requirements.txt", "python"), ("package.json", "node"),
    ("go.mod", "go"), ("Cargo.toml", "rust"), ("pom.xml", "java"),
    ("build.gradle", "java"), ("composer.json", "php"), ("Gemfile", "ruby"),
    ("Dockerfile", "docker"), ("docker-compose.yml", "docker"),
    ("Makefile", "make"), ("CMakeLists.txt", "cmake"), (".csproj", "dotnet"),
]
TEST_DIRS = ["tests", "test", "spec", "__tests__", "t"]

EXT_LANG = {".py": "python", ".js": "javascript", ".ts": "typescript",
            ".tsx": "typescript", ".jsx": "javascript", ".go": "go",
            ".rs": "rust", ".java": "java", ".rb": "ruby", ".php": "php",
            ".c": "c", ".h": "c", ".cpp": "cpp", ".hpp": "cpp",
            ".cs": "csharp", ".kt": "kotlin", ".swift": "swift",
            ".php": "php", ".sql": "sql", ".md": "markdown", ".sh": "shell",
            ".yml": "yaml", ".yaml": "yaml", ".json": "json", ".html": "html"}


def _load() -> Dict[str, Dict[str, Any]]:
    global _CACHE
    if _CACHE is None:
        try:
            raw = json.loads(CARDS_FILE.read_text(encoding="utf-8"))
            _CACHE = raw if isinstance(raw, dict) else {}
        except Exception:
            _CACHE = {}
        # a partial checkout (".part-<pid>") is NOT a clone: never claim present
        for slug, rec in (_CACHE or {}).items():
            if not isinstance(rec, dict):
                continue
            clone = str(rec.get("clone_path") or "")
            if ".part-" in clone or not clone or not Path(clone).is_dir():
                if rec.get("present"):
                    rec["present"] = False
                    rec["present_note"] = "partial or missing checkout"
                continue
            # only list entry points that still exist on this disk
            points = rec.get("entry_points") or []
            if points:
                live = [name for name in points
                        if Path(clone, str(name)).exists()]
                if live != points:
                    rec["entry_points"] = live
                    rec["entry_points_note"] = "missing files dropped from the card"

    return _CACHE


def reload() -> Dict[str, Dict[str, Any]]:
    global _CACHE
    _CACHE = None
    return _load()


def cards() -> Dict[str, Dict[str, Any]]:
    return _load()


def card(slug: str) -> Dict[str, Any]:
    key = str(slug or "").lower().strip("/")
    found = _load().get(key)
    if found is None:
        return {"ok": False, "error": "repo %r unknown (no card yet)" % slug}
    out = {"ok": True}
    out.update(found)
    return out


def _slug_tool_name(slug: str) -> str:
    ident = re.sub(r"[^a-z0-9]+", "_", slug.lower()).strip("_")
    return "repo_card_" + ident[:64]


def repo_cards_status(op: str = "status", limit: int = 20) -> Dict[str, Any]:
    data = _load()
    rows = list(data.values())
    present = [r for r in rows if r.get("present")]
    if str(op or "").lower() in ("list", "rows"):
        return {"ok": True, "total": len(rows),
                "rows": rows[: max(1, min(int(limit or 20), 500))]}
    lic = {}
    for r in present:
        spdx = ((r.get("license") or {}).get("spdx") or "unknown")
        lic[spdx] = lic.get(spdx, 0) + 1
    return {"ok": True, "cards": len(rows), "cloned": len(present),
            "not_cloned": len(rows) - len(present),
            "licenses": dict(sorted(lic.items(), key=lambda t: -t[1])),
            "with_entry_points": sum(1 for r in present if r.get("entry_points")),
            "with_tests_dir": sum(1 for r in present if r.get("test_dirs"))}


def repo_cards_route(task: str = "", k: int = 5) -> Dict[str, Any]:
    words = [w for w in re.split(r"[^a-z0-9]+", str(task or "").lower()) if len(w) > 2]
    if not words:
        return {"ok": False, "error": "task string chahiye"}
    scored = []
    for slug, rec in _load().items():
        hay = (slug + " " + " ".join(rec.get("entry_points") or [])
               + " " + " ".join(rec.get("languages") or [])).lower()
        score = sum(1 for w in words if w in hay)
        if score:
            scored.append((score, slug, rec))
    scored.sort(key=lambda t: (-t[0], t[1]))
    k = max(1, min(int(k or 5), 25))
    return {"ok": True, "task": task,
            "matches": [{"repo": slug, "present": rec.get("present"),
                         "languages": rec.get("languages"),
                         "tool": _slug_tool_name(slug), "score": sc}
                        for sc, slug, rec in scored[:k]]}


def tools() -> Dict[str, Dict[str, Any]]:
    out: Dict[str, Dict[str, Any]] = {}
    for slug in _load():
        name = _slug_tool_name(slug)

        def _tool(_slug: str = slug, **kwargs: Any) -> Dict[str, Any]:
            return card(_slug)

        _tool.__name__ = name
        out[name] = {"func": _tool,
                     "desc": ("Verified repo card: %s (clone facts, licence, "
                              "entry points)." % slug)[:300],
                     "params": []}
    out["repo_cards_status"] = {
        "func": repo_cards_status,
        "desc": "Repo-card registry: how many of the given repos are cloned "
                "with verified facts.",
        "params": ["op", "limit"]}
    out["repo_cards_route"] = {
        "func": repo_cards_route,
        "desc": "Find a repo card by task keywords (languages/entry points).",
        "params": ["task", "k"]}
    return out
