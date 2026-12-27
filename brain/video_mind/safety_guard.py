"""Stage 0: validate a video before any frame is decoded."""

from __future__ import annotations

import os
import re
from typing import Dict, List

_ALLOWED = {".mp4", ".mkv", ".mov", ".avi", ".webm", ".m4v", ".wmv", ".flv", ".ts", ".mpg", ".mpeg"}
_MAX_BYTES = 2 * 1024 * 1024 * 1024
_DANGEROUS = re.compile(r"[\x00-\x1f<>|;`$]")


def check_video(path: str) -> Dict[str, object]:
    """Return {ok, path, bytes, ext, problems}. Read-only."""
    problems: List[str] = []
    if not path or not isinstance(path, str):
        return {"ok": False, "problems": ["path required"]}
    if _DANGEROUS.search(path):
        problems.append("path contains control or shell characters")
    p = os.path.abspath(path)
    if not os.path.exists(p):
        return {"ok": False, "path": p, "problems": problems + ["file not found"]}
    if not os.path.isfile(p):
        return {"ok": False, "path": p, "problems": problems + ["not a file"]}
    ext = os.path.splitext(p)[1].lower()
    if ext not in _ALLOWED:
        problems.append(f"unsupported extension: {ext or '(none)'}")
    size = os.path.getsize(p)
    if size == 0:
        problems.append("empty file")
    if size > _MAX_BYTES:
        problems.append(f"file too large: {size} bytes (limit {_MAX_BYTES})")
    return {"ok": not problems, "path": p, "bytes": size, "ext": ext, "problems": problems}


def scan_text(text: str) -> Dict[str, object]:
    """Flag unsafe characters in text that is about to be rendered or executed."""
    hits = sorted({m.group(0) for m in _DANGEROUS.finditer(text or "")})
    return {"clean": not hits, "hits": hits, "chars": len(text or "")}
