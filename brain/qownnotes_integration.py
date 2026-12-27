"""QOwnNotes — markdown vault contract (600-list #209).

Upstream: https://github.com/pbek/QOwnNotes
License: **GPL-2.0** (verified via GitHub API 2026-12-10). No code is copied;
this module independently parses QOwnNotes-style plain markdown notes (front
matter + inline ``#tags`` + todo lines) into a vault summary.

Ops (offline, deterministic)
    parse_note(text)          one markdown note -> record + tags + todos
    vault_summary(notes)      tag cloud, todo counts, word totals
    info()
"""

from __future__ import annotations

import re
from typing import Any, Dict, List

REPO = "https://github.com/pbek/QOwnNotes"
LICENSE = "GPL-2.0"
LICENSE_VERIFIED = "GitHub API license.spdx_id == GPL-2.0 (2026-12-10); no code copied"
MAX_TEXT = 500_000
TAG_RE = re.compile(r"(?<![\w#])#([A-Za-z][\w/-]{0,40})")
TODO_RE = re.compile(r"^\s*[-*]\s+\[( |x|X)\]\s+(.*)$")


def _text(value: Any, limit: int = 2000) -> str:
    s = "" if value is None else str(value)
    return s[:limit]


def parse_note(payload: str, name: str = "") -> Dict[str, Any]:
    """Parse one QOwnNotes markdown note (offline)."""
    if not isinstance(payload, str):
        return {"ok": False, "error": "payload must be a string"}
    if len(payload) > MAX_TEXT:
        return {"ok": False, "error": f"note too large (> {MAX_TEXT} bytes)"}
    text = _text(payload).replace("\r\n", "\n")
    meta: Dict[str, str] = {}
    body = text
    match = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, re.S)
    if match:
        for line in match.group(1).split("\n"):
            if ":" in line:
                key, _, value = line.partition(":")
                meta[key.strip().lower()] = value.strip()
        body = match.group(2)
    tags = sorted({t.lower() for t in TAG_RE.findall(body)})
    for key in ("tags", "tag"):
        if meta.get(key):
            for part in re.split(r"[,\s]+", meta[key].strip("[]")):
                if part and part.startswith("#"):
                    tags.append(part[1:].lower())
            tags = sorted(set(tags))
    todos: List[Dict[str, Any]] = []
    for line in body.split("\n"):
        hit = TODO_RE.match(line)
        if hit:
            todos.append({"done": hit.group(1).lower() == "x",
                          "text": hit.group(2).strip()[:200]})
    title = ""
    for line in body.split("\n"):
        if line.startswith("# "):
            title = line[2:].strip()[:200]
            break
    words = [w for w in re.split(r"\s+", re.sub(r"[#*_>`-]", " ", body)) if w]
    return {"ok": True, "name": _text(name, 200), "title": title,
            "tags": tags, "frontmatter": meta, "todos": todos,
            "todo_open": sum(1 for t in todos if not t["done"]),
            "words": len(words), "chars": len(text)}


def vault_summary(notes: Any) -> Dict[str, Any]:
    """Aggregate a vault of parsed notes (offline)."""
    if not isinstance(notes, (list, tuple)):
        return {"ok": False, "error": "notes must be a list"}
    total_words = total_chars = open_todos = done_todos = 0
    tag_counts: Dict[str, int] = {}
    parsed = 0
    for note in notes:
        if not isinstance(note, dict):
            continue
        parsed += 1
        total_words += int(note.get("words") or 0)
        total_chars += int(note.get("chars") or 0)
        open_todos += int(note.get("todo_open") or 0)
        done_todos += sum(1 for t in note.get("todos") or [] if isinstance(t, dict) and t.get("done"))
        for tag in note.get("tags") or []:
            tag_counts[str(tag)] = tag_counts.get(str(tag), 0) + 1
    cloud = [{"tag": k, "count": v}
             for k, v in sorted(tag_counts.items(), key=lambda kv: (-kv[1], kv[0]))[:30]]
    return {"ok": True, "notes": parsed, "total_words": total_words,
            "total_chars": total_chars, "todos_open": open_todos,
            "todos_done": done_todos, "tag_cloud": cloud}


def info() -> Dict[str, Any]:
    return {
        "number": 209,
        "name": "QOwnNotes",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["parse_note", "vault_summary", "info"],
        "native_tools": ["qon_note", "qon_vault", "qon_info"],
        "note": "independent markdown-vault parser; GPL-2.0 code not copied",
    }


def tool_note(payload: str, name: str = "") -> Dict[str, Any]:
    return parse_note(payload, name)


def tool_vault(notes: Any) -> Dict[str, Any]:
    return vault_summary(notes)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "parse_note", "vault_summary", "info",
           "tool_note", "tool_vault", "tool_info"]
