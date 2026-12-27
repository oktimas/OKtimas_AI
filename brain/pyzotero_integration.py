"""pyzotero — Zotero library client, native OKTIMAS integration (repo #13).

Upstream: https://github.com/urschrei/pyzotero
License: **Blue Oak Model License 1.0.0** (permissive, verified from
``LICENSE.md`` on 2026-12-06). Source is NOT vendored; the installed PyPI
package ``pyzotero`` is wrapped in offline-first OKTIMAS ops.

Ops
    normalize_item(item)          Zotero item JSON -> compact record (offline)
    items_to_csl(items)           Zotero items -> CSL-JSON (offline)
    filter_items(items, ...)      query/tag/type filtering (offline)
    fetch_items(library_id, ...)  remote Zotero API (opt-in network)
    local_items(library_id)       Zotero desktop local API (opt-in local)
    info()

Safety
    * Remote network: ``allow_network=True`` + ``ZOTERO_API_KEY`` env only.
    * Local desktop API: ``allow_local=True`` and only 127.0.0.1.
    * Secrets never logged or returned. Errors -> ``{"ok": False}``.
"""

from __future__ import annotations

import os
import re
from typing import Any, Dict, Iterable, List, Optional

REPO = "https://github.com/urschrei/pyzotero"
PACKAGE = "pyzotero"
PINNED_VERSION = "1.18.0"
LICENSE = "Blue Oak Model License 1.0.0"
LICENSE_VERIFIED = "LICENSE.md text = Blue Oak Model License 1.0.0 (2026-12-06)"
MAX_ITEMS = 500

try:  # optional dependency
    import pyzotero  # type: ignore
    from pyzotero import zotero as _zotero_module  # type: ignore

    AVAILABLE = True
    LOAD_ERROR: Optional[str] = None
    try:
        from importlib import metadata as _md

        INSTALLED_VERSION = _md.version("pyzotero")
    except Exception:
        INSTALLED_VERSION = getattr(pyzotero, "__version__", "unknown")
except BaseException as exc:  # pragma: no cover
    pyzotero = None  # type: ignore
    _zotero_module = None  # type: ignore
    AVAILABLE = False
    LOAD_ERROR = f"{type(exc).__name__}: {exc}"
    INSTALLED_VERSION = ""


def _text(value: Any, limit: int = 4000) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def _creator_name(raw: Any) -> Dict[str, str]:
    if not isinstance(raw, dict):
        return {"name": _text(raw, 200), "last": "", "first": ""}
    name = raw.get("name") or ""
    last = raw.get("lastName") or raw.get("last") or ""
    first = raw.get("firstName") or raw.get("first") or ""
    display = _text(name or f"{first} {last}".strip(), 200)
    return {"name": display, "last": _text(last, 120), "first": _text(first, 120)}


def normalize_item(item: Dict[str, Any]) -> Dict[str, Any]:
    """Normalise a Zotero item JSON into a compact OKTIMAS record."""
    if not isinstance(item, dict):
        raise ValueError("Zotero item must be a mapping")
    data = item.get("data") if isinstance(item.get("data"), dict) else item
    creators = [_creator_name(c) for c in (data.get("creators") or [])]
    date = _text(data.get("date"), 60)
    year_match = re.search(r"(1[5-9]|20)\d{2}", date)
    tags = []
    for tag in data.get("tags") or []:
        if isinstance(tag, dict) and tag.get("tag"):
            tags.append(_text(tag["tag"], 120))
        elif isinstance(tag, str):
            tags.append(_text(tag, 120))
    return {
        "key": _text(item.get("key") or data.get("key"), 40),
        "version": item.get("version") or data.get("version") or 0,
        "item_type": _text(data.get("itemType"), 60),
        "title": _text(data.get("title"), 1000),
        "creators": creators,
        "date": date,
        "year": year_match.group(0) if year_match else "",
        "doi": _text(data.get("DOI"), 300),
        "url": _text(data.get("url"), 600),
        "abstract": _text(data.get("abstractNote"), 4000),
        "publication": _text(data.get("publicationTitle") or data.get("bookTitle"), 400),
        "volume": _text(data.get("volume"), 40),
        "issue": _text(data.get("issue"), 40),
        "pages": _text(data.get("pages"), 60),
        "tags": tags[:50],
        "collections": [_text(c, 40) for c in (data.get("collections") or [])][:50],
    }


def items_to_csl(items: Iterable[Any]) -> Dict[str, Any]:
    """Convert Zotero items to CSL-JSON items (offline bridge)."""
    type_map = {
        "journalArticle": "article-journal", "book": "book", "bookSection": "chapter",
        "conferencePaper": "paper-conference", "thesis": "thesis", "report": "report",
        "webpage": "webpage", "preprint": "article", "manuscript": "manuscript",
        "newspaperArticle": "article-newspaper", "magazineArticle": "article-magazine",
    }
    out = []
    for item in items or []:
        try:
            rec = normalize_item(item)
        except Exception:
            continue
        authors = []
        for c in rec["creators"]:
            if c["last"] or c["first"]:
                authors.append({"family": c["last"], "given": c["first"]})
            elif c["name"]:
                authors.append({"literal": c["name"]})
        csl = {
            "id": rec["key"] or rec["title"],
            "type": type_map.get(rec["item_type"], "article"),
            "title": rec["title"],
            "author": authors,
            "container-title": rec["publication"],
            "volume": rec["volume"],
            "issue": rec["issue"],
            "page": rec["pages"],
            "DOI": rec["doi"],
            "URL": rec["url"],
            "issued": {"date-parts": [[int(rec["year"])]]} if rec["year"] else {},
        }
        out.append({k: v for k, v in csl.items() if v not in ("", [], {})})
    return {"ok": True, "count": len(out), "items": out}


def filter_items(items: Iterable[Any], query: str = "", tag: str = "",
                 item_type: str = "", limit: int = 50) -> Dict[str, Any]:
    """Offline substring/tag/type filtering over normalised items."""
    needle = _text(query, 200).casefold()
    tag_n = _text(tag, 120).casefold()
    type_n = _text(item_type, 60).casefold()
    hits: List[Dict[str, Any]] = []
    for item in items or []:
        try:
            rec = normalize_item(item)
        except Exception:
            continue
        if type_n and rec["item_type"].casefold() != type_n:
            continue
        if tag_n and tag_n not in {t.casefold() for t in rec["tags"]}:
            continue
        if needle:
            pool = " ".join([rec["title"], rec["abstract"], rec["publication"],
                             rec["doi"], " ".join(rec["tags"])]).casefold()
            if needle not in pool:
                continue
        hits.append(rec)
        if len(hits) >= max(1, min(int(limit or 50), MAX_ITEMS)):
            break
    return {"ok": True, "count": len(hits), "items": hits}


def _client(library_id: Any, *, local: bool = False, library_type: str = "user") -> Any:
    if not AVAILABLE:
        raise RuntimeError(f"pyzotero not installed ({LOAD_ERROR})")
    if local:
        return _zotero_module.Zotero(str(int(library_id)), "user", "", local=True)
    api_key = os.getenv("ZOTERO_API_KEY", "")
    if not api_key:
        raise RuntimeError("ZOTERO_API_KEY is not set")
    return _zotero_module.Zotero(str(int(library_id)), library_type, api_key)


def fetch_items(library_id: Any, *, allow_network: bool = False,
                library_type: str = "user", limit: int = 25,
                client: Any = None) -> Dict[str, Any]:
    """Fetch items from the remote Zotero API (opt-in network)."""
    if not allow_network:
        return {"ok": False, "error": "network disabled: pass allow_network=True (user-approved)"}
    try:
        zot = client or _client(library_id, library_type=library_type)
        items = zot.items(limit=max(1, min(int(limit or 25), MAX_ITEMS)))
        records = [normalize_item(i) for i in items if isinstance(i, dict)]
        return {"ok": True, "count": len(records), "items": records}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def local_items(library_id: Any, *, allow_local: bool = False, limit: int = 25,
                client: Any = None) -> Dict[str, Any]:
    """Read from Zotero desktop's local API (localhost only, opt-in)."""
    if not allow_local:
        return {"ok": False, "error": "local API disabled: pass allow_local=True (Zotero desktop must run)"}
    try:
        zot = client or _client(library_id, local=True)
        items = zot.items(limit=max(1, min(int(limit or 25), MAX_ITEMS)))
        records = [normalize_item(i) for i in items if isinstance(i, dict)]
        return {"ok": True, "count": len(records), "items": records, "source": "local-desktop-api"}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def info() -> Dict[str, Any]:
    return {
        "number": 13,
        "name": "pyzotero",
        "repo": REPO,
        "package": PACKAGE,
        "pinned_version": PINNED_VERSION,
        "installed_version": INSTALLED_VERSION,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": AVAILABLE,
        "load_error": LOAD_ERROR,
        "network_policy": "remote: allow_network=True + ZOTERO_API_KEY; local: allow_local=True (127.0.0.1)",
        "env_optional": ["ZOTERO_API_KEY"],
        "env_present": {"ZOTERO_API_KEY": bool(os.getenv("ZOTERO_API_KEY"))},
        "dependency_note": "pyzotero wants httpx2>=2.18; env has older httpx2. Offline ops unaffected, live calls may fail.",
        "ops": ["normalize_item", "items_to_csl", "filter_items", "fetch_items", "local_items", "info"],
        "native_tools": ["zotero_items", "zotero_local", "zotero_csl", "zotero_info"],
        "limits": {"max_items": MAX_ITEMS},
    }


def tool_items(library_id: Any, allow_network: bool = False, library_type: str = "user",
               limit: int = 25) -> Dict[str, Any]:
    return fetch_items(library_id, allow_network=allow_network,
                       library_type=library_type, limit=limit)


def tool_local(library_id: Any, allow_local: bool = False, limit: int = 25) -> Dict[str, Any]:
    return local_items(library_id, allow_local=allow_local, limit=limit)


def tool_csl(items: Any) -> Dict[str, Any]:
    return items_to_csl(items)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "PACKAGE", "PINNED_VERSION", "LICENSE", "AVAILABLE",
           "INSTALLED_VERSION", "normalize_item", "items_to_csl", "filter_items",
           "fetch_items", "local_items", "info", "tool_items", "tool_local",
           "tool_csl", "tool_info"]
