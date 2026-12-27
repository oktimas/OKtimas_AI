"""TiddlyWiki5 — tiddler store format (600-list #192).

Upstream: https://github.com/TiddlyWiki/TiddlyWiki5
License: **NOASSERTION on GitHub API** (in-tree BSD-3 + wiki content licenses) —
verified 2026-12-15. No code is copied; this module independently parses the
public TiddlyWiki **.tid file** and **JSON store** formats.

Ops (offline, deterministic)
    parse_tid(text)         one .tid file (fields + text) -> tiddler
    parse_store(payload)    {"tiddlers": {...}} JSON -> normalized tiddlers
    tag_cloud(tiddlers)     tag frequency
    info()
"""

from __future__ import annotations

import json
import re
from typing import Any, Dict, List

REPO = "https://github.com/TiddlyWiki/TiddlyWiki5"
LICENSE = "NOASSERTION (in-tree BSD-3 + content licenses)"
LICENSE_VERIFIED = "GitHub API NOASSERTION 2026-12-15; independent format parser"


def _text(value: Any, limit: int = 500) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def _tags(value: Any) -> List[str]:
    if isinstance(value, list):
        return [_text(t, 80) for t in value][:30]
    if isinstance(value, str):
        if value.strip().startswith("["):
            inner = value.strip()[1:-1]
            return [_text(t.strip().strip("[]"), 80) for t in inner.split("],[") if t.strip()]
        return [_text(t.strip().strip("[]"), 80) for t in value.split() if t.strip()][:30]
    return []


def parse_tid(payload: str) -> Dict[str, Any]:
    """Parse one TiddlyWiki .tid file (offline)."""
    if not isinstance(payload, str):
        return {"ok": False, "error": "payload must be a string"}
    text = payload.replace("\r\n", "\n").replace("\r", "\n")
    head, _, body = text.partition("\n\n")
    fields: Dict[str, str] = {}
    for line in head.split("\n"):
        if ":" in line:
            key, _, value = line.partition(":")
            fields[_text(key, 60).lower()] = _text(value, 4000)
    title = fields.get("title", "")
    if not title:
        return {"ok": False, "error": "tiddler has no title field"}
    return {"ok": True, "tiddler": {
        "title": title,
        "type": fields.get("type", ""),
        "creator": fields.get("creator", ""),
        "created": fields.get("created", ""),
        "modified": fields.get("modified", ""),
        "tags": _tags(fields.get("tags", "")),
        "text_chars": len(body),
        "text": _text(body, 5000),
    }}


def parse_store(payload: Any) -> Dict[str, Any]:
    """Parse a TiddlyWiki JSON store (offline)."""
    if isinstance(payload, str):
        try:
            data = json.loads(payload)
        except Exception as exc:
            return {"ok": False, "error": f"invalid JSON: {exc}"}
    else:
        data = payload
    if isinstance(data, dict) and isinstance(data.get("tiddlers"), dict):
        raw = data["tiddlers"]
    elif isinstance(data, dict):
        raw = data
    else:
        return {"ok": False, "error": "store must be an object"}
    tiddlers: List[Dict[str, Any]] = []
    for title, fields in list(raw.items())[:5000]:
        if not isinstance(fields, dict):
            continue
        tiddlers.append({
            "title": _text(fields.get("title") or title, 300),
            "type": _text(fields.get("type"), 80),
            "tags": _tags(fields.get("tags")),
            "modified": _text(fields.get("modified"), 40),
            "text_chars": len(_text(fields.get("text"), 100000)),
        })
    return {"ok": True, "count": len(tiddlers), "tiddlers": tiddlers}


def tag_cloud(tiddlers: Any) -> Dict[str, Any]:
    """Tag frequency over tiddlers (offline)."""
    if not isinstance(tiddlers, (list, tuple)):
        return {"ok": False, "error": "tiddlers must be a list"}
    counts: Dict[str, int] = {}
    for tiddler in tiddlers:
        if not isinstance(tiddler, dict):
            continue
        for tag in tiddler.get("tags") or []:
            name = _text(tag, 80)
            if name:
                counts[name] = counts.get(name, 0) + 1
    ordered = [{"tag": k, "count": v}
               for k, v in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:30]]
    return {"ok": True, "tiddlers": len(tiddlers), "tags": ordered}


def info() -> Dict[str, Any]:
    return {
        "number": 192,
        "name": "TiddlyWiki5",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["parse_tid", "parse_store", "tag_cloud", "info"],
        "native_tools": ["tw_tid", "tw_store", "tw_tags", "tw_info"],
        "note": "independent .tid/JSON store parser; no code copied",
    }


def tool_tid(payload: str) -> Dict[str, Any]:
    return parse_tid(payload)


def tool_store(payload: Any) -> Dict[str, Any]:
    return parse_store(payload)


def tool_tags(tiddlers: Any) -> Dict[str, Any]:
    return tag_cloud(tiddlers)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "parse_tid", "parse_store", "tag_cloud", "info",
           "tool_tid", "tool_store", "tool_tags", "tool_info"]
