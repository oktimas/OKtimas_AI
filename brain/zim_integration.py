"""Zim Desktop Wiki — page/wiki format (600-list #207).

Upstream: https://github.com/zim-desktop-wiki/zim-desktop-wiki
License: **GPL-2.0** (verified via GitHub API 2026-12-15; the list's old slug
`zim-wiki/zim-desktop-wiki` is 404, the maintained repo is the same project).
No code is copied; this module independently parses the public Zim page syntax.

Ops (offline, deterministic)
    parse_page(text)      headings/bullets/checkboxes/links + stats
    info()
"""

from __future__ import annotations

import re
from typing import Any, Dict, List

REPO = "https://github.com/zim-desktop-wiki/zim-desktop-wiki"
LICENSE = "GPL-2.0"
LICENSE_VERIFIED = "GitHub API license.spdx_id == GPL-2.0 (2026-12-15); independent parser"
MAX_TEXT = 2_000_000
HEADING_RE = re.compile(r"^(\s*)(={2,6})\s*(.+?)\s*\2\s*$")
CHECKBOX_RE = re.compile(r"^(\s*)[*-]\s*\[( |x|X)\*?\]\s*(.*)$")
BULLET_RE = re.compile(r"^(\s*)[*-]\s+(?!\[)(.*)$")
LINK_RE = re.compile(r"\[\[([^\]|]+)(?:\|([^\]]+))?\]\]")


def _text(value: Any, limit: int = 500) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def parse_page(payload: str) -> Dict[str, Any]:
    """Parse a Zim wiki page (offline)."""
    if not isinstance(payload, str):
        return {"ok": False, "error": "payload must be a string"}
    if len(payload) > MAX_TEXT:
        return {"ok": False, "error": f"page too large (> {MAX_TEXT} bytes)"}
    text = payload.replace("\r\n", "\n").replace("\r", "\n")
    headings: List[Dict[str, Any]] = []
    bullets = 0
    todos: List[Dict[str, Any]] = []
    links: List[str] = []
    for raw in text.split("\n"):
        line = raw.rstrip()
        heading = HEADING_RE.match(line)
        if heading:
            level = max(1, 7 - len(heading.group(2)))
            headings.append({"level": level, "text": _text(heading.group(3), 300)})
            continue
        check = CHECKBOX_RE.match(line)
        if check:
            todos.append({"done": check.group(2).lower() == "x",
                          "text": _text(check.group(3), 300)})
            continue
        if BULLET_RE.match(line):
            bullets += 1
            continue
        for match in LINK_RE.finditer(line):
            links.append(_text(match.group(1), 200))
    words = [w for w in re.split(r"\s+", text) if w]
    return {"ok": True, "headings": headings, "heading_count": len(headings),
            "bullets": bullets, "todos": todos,
            "todos_open": sum(1 for t in todos if not t["done"]),
            "todos_done": sum(1 for t in todos if t["done"]),
            "links": sorted(set(links))[:100], "words": len(words)}


def info() -> Dict[str, Any]:
    return {
        "number": 207,
        "name": "Zim Desktop Wiki",
        "repo": REPO,
        "list_url": "https://github.com/zim-wiki/zim-desktop-wiki (old slug, 404)",
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["parse_page", "info"],
        "native_tools": ["zim_page", "zim_info"],
        "note": "independent Zim page-syntax parser; GPL-2.0 code not copied",
    }


def tool_page(payload: str) -> Dict[str, Any]:
    return parse_page(payload)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "parse_page", "info", "tool_page", "tool_info"]
