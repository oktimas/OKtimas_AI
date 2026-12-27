"""TriliumNext Notes — ETAPI contract (600-list #193).

Upstream: https://github.com/TriliumNext/Notes
License: **AGPL-3.0** (verified via GitHub API 2026-12-10; repo archived upstream).
No code is copied; this module independently implements the public ETAPI note
contract (create-note payload + note JSON normalisation).

Ops (offline, deterministic)
    note_payload(parent_id, title, content, kind)   create-note payload
    normalize_note(note)                            ETAPI note JSON -> record
    info()
"""

from __future__ import annotations

import re
from typing import Any, Dict

REPO = "https://github.com/TriliumNext/Notes"
LICENSE = "AGPL-3.0"
LICENSE_VERIFIED = "GitHub API license.spdx_id == AGPL-3.0 (2026-12-10); no code copied"
KINDS = ("text", "code", "file", "image", "search", "relation", "noteMap", "launcher",
         "doc", "contentWidget", "render")


def _text(value: Any, limit: int = 2000) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def note_payload(parent_id: str, title: str, content: str = "",
                 kind: str = "text", note_id: str = "") -> Dict[str, Any]:
    """Build an ETAPI create-note payload (offline)."""
    parent = _text(parent_id, 80)
    name = _text(title, 300)
    body = _text(content, 200_000)
    note_type = _text(kind, 40)
    if not parent:
        return {"ok": False, "error": "parent_id is required"}
    if not name:
        return {"ok": False, "error": "title is required"}
    if note_type not in KINDS:
        return {"ok": False, "error": f"type must be one of {KINDS}"}
    payload: Dict[str, Any] = {"parentNoteId": parent, "title": name,
                               "type": note_type, "content": body}
    if note_id:
        payload["noteId"] = _text(note_id, 80)
    return {"ok": True, "payload": payload, "endpoint": "/etapi/create-note"}


def normalize_note(item: Any) -> Dict[str, Any]:
    """Normalize an ETAPI note object (offline)."""
    if not isinstance(item, dict):
        raise ValueError("note must be a mapping")
    attrs = item.get("attributes") or []
    labels = []
    for attr in attrs if isinstance(attrs, list) else []:
        if isinstance(attr, dict) and attr.get("type") == "label":
            labels.append(_text(attr.get("name"), 80))
    return {
        "note_id": _text(item.get("noteId") or item.get("id"), 80),
        "title": _text(item.get("title"), 300),
        "type": _text(item.get("type"), 40),
        "is_protected": bool(item.get("isProtected")),
        "date_created": _text(item.get("dateCreated"), 40),
        "date_modified": _text(item.get("dateModified"), 40),
        "labels": labels[:20],
        "content_chars": len(_text(item.get("content"), 200_000)),
    }


def info() -> Dict[str, Any]:
    return {
        "number": 193,
        "name": "TriliumNext Notes",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["note_payload", "normalize_note", "info"],
        "native_tools": ["trilium_payload", "trilium_note", "trilium_info"],
        "note": "independent ETAPI contract; AGPL code not copied",
    }


def tool_payload(parent_id: str, title: str, content: str = "",
                 kind: str = "text", note_id: str = "") -> Dict[str, Any]:
    return note_payload(parent_id, title, content, kind, note_id)


def tool_note(item: Any) -> Dict[str, Any]:
    try:
        return {"ok": True, "note": normalize_note(item)}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "KINDS", "note_payload", "normalize_note", "info",
           "tool_payload", "tool_note", "tool_info"]
