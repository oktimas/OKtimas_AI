"""Zotero Translators — item JSON contract (600-list #229).

Upstream: https://github.com/zotero/translators
License: **NO LICENSE DECLARED** on GitHub (API `license: null`, 2026-12-10).
No code is copied; this module independently parses the public Zotero item JSON
shape (the data format translators emit).

Ops (offline, deterministic)
    parse_items(payload)        Zotero item JSON (list/object) -> normalized items
    duplicates(items)           DOI / ISBN / title collisions
    info()
"""

from __future__ import annotations

import json
import re
from typing import Any, Dict, List

REPO = "https://github.com/zotero/translators"
LICENSE = "none declared (no license on GitHub)"
LICENSE_VERIFIED = "GitHub API license: null (2026-12-10); independent JSON parser only"
MAX_TEXT = 5_000_000
MAX_ITEMS = 5_000


def _text(value: Any, limit: int = 500) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def _normalize(item: Dict[str, Any]) -> Dict[str, Any]:
    creators = item.get("creators") or []
    names: List[str] = []
    for creator in creators:
        if not isinstance(creator, dict):
            continue
        if creator.get("lastName") or creator.get("firstName"):
            names.append(_text((creator.get("lastName") or "") + ", " +
                               (creator.get("firstName") or ""), 200).strip(", "))
        elif creator.get("name"):
            names.append(_text(creator["name"], 200))
    return {
        "key": _text(item.get("key") or item.get("id"), 120),
        "item_type": _text(item.get("itemType"), 60),
        "title": _text(item.get("title"), 500),
        "creators": names[:20],
        "date": _text(item.get("date"), 60),
        "year": _text(item.get("year") or (re.search(r"(\d{4})", _text(item.get("date"), 60)) or [""])[0], 6),
        "doi": _text(item.get("DOI"), 200).lower(),
        "isbn": _text(item.get("ISBN"), 40),
        "url": _text(item.get("url"), 400),
        "publication": _text(item.get("publicationTitle") or item.get("bookTitle") or
                             item.get("publisher"), 300),
        "tags": [_text(t.get("tag") if isinstance(t, dict) else t, 60)
                 for t in (item.get("tags") or [])][:20],
    }


def parse_items(payload: Any) -> Dict[str, Any]:
    """Parse Zotero item JSON into normalized records (offline)."""
    if isinstance(payload, str):
        if len(payload) > MAX_TEXT:
            return {"ok": False, "error": f"payload too large (> {MAX_TEXT} bytes)"}
        try:
            data = json.loads(payload)
        except Exception as exc:
            return {"ok": False, "error": f"invalid JSON: {exc}"}
    else:
        data = payload
    if isinstance(data, dict):
        data = [data]
    if not isinstance(data, list):
        return {"ok": False, "error": "payload must be a list of items"}
    items: List[Dict[str, Any]] = []
    for item in data[:MAX_ITEMS]:
        if isinstance(item, dict):
            items.append(_normalize(item))
    return {"ok": True, "count": len(items), "items": items}


def duplicates(items: Any) -> Dict[str, Any]:
    """Find items sharing DOI/ISBN (or title within same type) (offline)."""
    if not isinstance(items, (list, tuple)):
        return {"ok": False, "error": "items must be a list"}
    seen: Dict[str, str] = {}
    groups: Dict[str, List[str]] = {}
    for item in items:
        if not isinstance(item, dict):
            continue
        rec = _normalize(item) if "item_type" not in item else item
        key = ""
        if rec.get("doi"):
            key = "doi:" + rec["doi"]
        elif rec.get("isbn"):
            key = "isbn:" + rec["isbn"]
        elif rec.get("title"):
            key = "title:" + re.sub(r"\s+", " ", rec["title"].casefold())
        if not key:
            continue
        label = rec.get("key") or rec.get("title") or "?"
        groups.setdefault(key, []).append(label)
    collisions = [{"match": k, "items": v} for k, v in groups.items() if len(v) > 1]
    return {"ok": True, "duplicates": collisions, "count": len(collisions)}


def info() -> Dict[str, Any]:
    return {
        "number": 229,
        "name": "Zotero Translators",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["parse_items", "duplicates", "info"],
        "native_tools": ["zotero_items", "zotero_dupes", "zotero_translators_info"],
        "limits": {"max_items": MAX_ITEMS},
        "note": "independent JSON-contract parser; no Zotero code copied",
    }


def tool_parse(payload: Any) -> Dict[str, Any]:
    return parse_items(payload)


def tool_dupes(items: Any) -> Dict[str, Any]:
    return duplicates(items)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "parse_items", "duplicates", "info",
           "tool_parse", "tool_dupes", "tool_info"]
