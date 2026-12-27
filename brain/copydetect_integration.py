"""CopyDetect — code plagiarism engine (600-list #597).

Upstream: https://github.com/blingenf/copydetect
License: **MIT** (verified via GitHub API 2026-12-10). Installed package
``copydetect==0.5.0`` is wrapped in OKTIMAS-native offline ops.

Note on numbering: this is **600-list** #597 (CopyDetect). The 1,189-list #597 is
gtfs_kit — numbering spaces are separate; always pair numbers with the list.

Ops (offline, real similarity engine)
    similarity(code_a, code_b)      token-based similarity of two snippets
    compare_many(items)             pairwise comparison of named snippets
    info()

Safety
    * Fully offline; temp files only (auto-deleted in finally).
    * Caps: snippet 200 KB, compare_many 20 items.
    * Errors -> {"ok": False}; never raises into the loop.
"""

from __future__ import annotations

import os
import re
import tempfile
from typing import Any, Dict, List

REPO = "https://github.com/blingenf/copydetect"
PACKAGE = "copydetect"
PINNED_VERSION = "0.5.0"
LICENSE = "MIT"
LICENSE_VERIFIED = "GitHub API license.spdx_id == MIT (2026-12-10)"
MAX_CHARS = 200_000
MAX_ITEMS = 20

try:  # optional dependency
    from copydetect import CodeFingerprint, compare_files  # type: ignore

    AVAILABLE = True
    LOAD_ERROR = None
    try:
        from importlib import metadata as _md

        INSTALLED_VERSION = _md.version("copydetect")
    except Exception:
        INSTALLED_VERSION = "unknown"
except BaseException as exc:  # pragma: no cover
    CodeFingerprint = compare_files = None  # type: ignore
    AVAILABLE = False
    LOAD_ERROR = f"{type(exc).__name__}: {exc}"
    INSTALLED_VERSION = ""


def _write_temp(code: str) -> str:
    fd, path = tempfile.mkstemp(suffix=".py", text=True)
    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(code)
    return path


def _token_count(code: str) -> int:
    return len(re.findall(r"\w+|[^\s\w]", code))


def _similarity(code_a: str, code_b: str, k: int = 10, win: int = 10,
                use_filter: bool = True) -> Dict[str, Any]:
    if not AVAILABLE:
        return {"ok": False, "available": False, "error": f"copydetect not installed ({LOAD_ERROR})"}
    if not isinstance(code_a, str) or not isinstance(code_b, str):
        return {"ok": False, "error": "both snippets must be strings"}
    if len(code_a) > MAX_CHARS or len(code_b) > MAX_CHARS:
        return {"ok": False, "error": f"snippet too large (> {MAX_CHARS} chars)"}
    if _token_count(code_a) < 30 or _token_count(code_b) < 30:
        return {"ok": False,
                "error": "snippet too small for reliable fingerprinting (min ~30 tokens)"}
    try:
        kk = max(5, min(int(k or 10), 100))
        ww = max(5, min(int(win or 10), 200))
    except Exception:
        return {"ok": False, "error": "k/win must be integers"}
    path_a = path_b = ""
    try:
        path_a = _write_temp(code_a)
        path_b = _write_temp(code_b)
        fp_a = CodeFingerprint(path_a, kk, ww, filter=bool(use_filter))
        fp_b = CodeFingerprint(path_b, kk, ww, filter=bool(use_filter))
        matches, (sim_a, sim_b), _ = compare_files(fp_a, fp_b)
        matches = int(matches)
        sim_a = round(float(sim_a), 6)
        sim_b = round(float(sim_b), 6)
        return {"ok": True, "matched_tokens": matches,
                "similarity_a": sim_a, "similarity_b": sim_b,
                "average": round((sim_a + sim_b) / 2, 6)}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    finally:
        for path in (path_a, path_b):
            if path and os.path.exists(path):
                try:
                    os.unlink(path)
                except OSError:
                    pass


def similarity(code_a: str, code_b: str) -> Dict[str, Any]:
    """Similarity of two code snippets (offline)."""
    return _similarity(code_a, code_b)


def compare_many(items: Any) -> Dict[str, Any]:
    """Pairwise comparison of named snippets: [{"name": "a", "code": "..."}] (offline)."""
    if not isinstance(items, (list, tuple)) or len(items) < 2:
        return {"ok": False, "error": "need at least two named snippets"}
    if len(items) > MAX_ITEMS:
        return {"ok": False, "error": f"too many items (> {MAX_ITEMS})"}
    clean: List[Dict[str, str]] = []
    for index, item in enumerate(items):
        if not isinstance(item, dict):
            return {"ok": False, "error": f"items[{index}] must be a mapping"}
        name = str(item.get("name") or f"item{index}")[:80]
        code = item.get("code")
        if not isinstance(code, str):
            return {"ok": False, "error": f"items[{index}].code must be a string"}
        clean.append({"name": name, "code": code})
    pairs: List[Dict[str, Any]] = []
    for i in range(len(clean)):
        for j in range(i + 1, len(clean)):
            out = _similarity(clean[i]["code"], clean[j]["code"])
            if out.get("ok"):
                pairs.append({"first": clean[i]["name"], "second": clean[j]["name"],
                              "average": out["average"],
                              "matched_tokens": out["matched_tokens"]})
    pairs.sort(key=lambda p: (-p["average"], p["first"], p["second"]))
    return {"ok": True, "items": len(clean), "pairs": pairs}


def info() -> Dict[str, Any]:
    return {
        "number": 597,
        "list": "600",
        "name": "CopyDetect",
        "repo": REPO,
        "package": PACKAGE,
        "pinned_version": PINNED_VERSION,
        "installed_version": INSTALLED_VERSION,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": AVAILABLE,
        "load_error": LOAD_ERROR,
        "offline": True,
        "ops": ["similarity", "compare_many", "info"],
        "native_tools": ["copydetect_similarity", "copydetect_many", "copydetect_info"],
        "limits": {"max_chars": MAX_CHARS, "max_items": MAX_ITEMS},
        "note": "real token-fingerprint similarity via the installed MIT package",
    }


def tool_similarity(code_a: str, code_b: str) -> Dict[str, Any]:
    return similarity(code_a, code_b)


def tool_many(items: Any) -> Dict[str, Any]:
    return compare_many(items)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "PACKAGE", "PINNED_VERSION", "LICENSE", "AVAILABLE",
           "INSTALLED_VERSION", "similarity", "compare_many", "info",
           "tool_similarity", "tool_many", "tool_info"]
