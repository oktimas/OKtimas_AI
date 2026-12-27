"""bibtexparser — native OKTIMAS integration (repo #9).

Upstream: https://github.com/sciunto-org/python-bibtexparser (MIT/BSD dual —
upstream license file kept by the package; verified shape recorded in ``info``).
Source is NOT vendored: the installed PyPI package (tested: 2.1.0) is wrapped
in deterministic, offline OKTIMAS ops.

Ops
    parse(text)          BibTeX text -> structured entries (offline)
    dump(entries)        structured entries -> BibTeX text via upstream writer
    to_csl(entries)      entries -> CSL-JSON (bridge for citeproc / Zotero)
    search(entries, q)   field-aware substring search (offline)
    info()               pinned metadata + availability, no secrets

Safety
    * Pure offline: this module never opens a socket.
    * Input caps: 2 MB text, 500 entries, 200 fields per entry.
    * Bad input returns ``{"ok": False, "error": ...}``; never raises into the loop.
"""

from __future__ import annotations

import re
from typing import Any, Dict, Iterable, List, Optional

REPO = "https://github.com/sciunto-org/python-bibtexparser"
PACKAGE = "bibtexparser"
PINNED_VERSION = "2.1.0"
LICENSE = "MIT OR BSD-3-Clause (dual, upstream LICENSE)"
MAX_TEXT = 2_000_000
MAX_ENTRIES = 500
MAX_FIELDS = 200

try:  # optional dependency
    import bibtexparser  # type: ignore
    from bibtexparser import Library, write_string  # type: ignore
    from bibtexparser.model import Entry as _Entry, Field as _Field  # type: ignore

    AVAILABLE = True
    LOAD_ERROR: Optional[str] = None
    try:
        from importlib import metadata as _md

        INSTALLED_VERSION = _md.version("bibtexparser")
    except Exception:
        INSTALLED_VERSION = getattr(bibtexparser, "__version__", "unknown")
except BaseException as exc:  # pragma: no cover
    bibtexparser = None  # type: ignore
    Library = write_string = None  # type: ignore
    _Entry = _Field = None  # type: ignore
    AVAILABLE = False
    LOAD_ERROR = f"{type(exc).__name__}: {exc}"
    INSTALLED_VERSION = ""


def _text(value: Any, limit: int = 4000) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s[:limit]


def _entry_to_dict(entry: Any) -> Dict[str, Any]:
    fields: Dict[str, str] = {}
    try:
        raw = entry.fields_dict or {}
    except Exception:
        raw = {}
    for idx, (name, field) in enumerate(raw.items()):
        if idx >= MAX_FIELDS:
            break
        value = getattr(field, "value", field)
        fields[_text(name, 120).lower()] = _text(value)
    return {
        "key": _text(getattr(entry, "key", ""), 200),
        "entry_type": _text(getattr(entry, "entry_type", ""), 80).lower(),
        "fields": fields,
    }


def parse(text: str, max_entries: int = MAX_ENTRIES) -> Dict[str, Any]:
    """Parse BibTeX text into structured entries (offline, deterministic)."""
    if not isinstance(text, str):
        return {"ok": False, "error": "text must be a string"}
    if len(text) > MAX_TEXT:
        return {"ok": False, "error": f"text too large ({len(text)} > {MAX_TEXT} bytes)"}
    if not AVAILABLE:
        return {"ok": False, "available": False, "error": f"bibtexparser not installed ({LOAD_ERROR})"}
    limit = max(1, min(int(max_entries or MAX_ENTRIES), MAX_ENTRIES))
    try:
        library = bibtexparser.parse_string(text)
        entries = [_entry_to_dict(e) for e in list(library.entries)[:limit]]
        failed = []
        for block in list(getattr(library, "failed_blocks", []) or [])[:20]:
            failed.append({
                "type": type(block).__name__,
                "error": _text(getattr(block, "error", ""), 400),
                "raw": _text(getattr(block, "raw", ""), 300),
            })
        return {"ok": True, "count": len(entries), "entries": entries,
                "failed_blocks": len(getattr(library, "failed_blocks", []) or []),
                "failed": failed}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def _validate_entries(entries: Any) -> List[Dict[str, Any]]:
    if not isinstance(entries, (list, tuple)):
        raise ValueError("entries must be a list")
    if len(entries) > MAX_ENTRIES:
        raise ValueError(f"too many entries ({len(entries)} > {MAX_ENTRIES})")
    clean: List[Dict[str, Any]] = []
    for idx, item in enumerate(entries):
        if not isinstance(item, dict):
            raise ValueError(f"entry {idx} must be a mapping")
        key = _text(item.get("key"), 200).strip()
        if not key:
            raise ValueError(f"entry {idx} needs a key")
        etype = (_text(item.get("entry_type") or item.get("type") or "misc", 80).strip().lower()
                 or "misc")
        fields = item.get("fields") or {}
        if not isinstance(fields, dict):
            raise ValueError(f"entry {idx} fields must be a mapping")
        clean_fields = {}
        for name, value in list(fields.items())[:MAX_FIELDS]:
            name_s = _text(name, 120).lower().strip()
            if name_s:
                clean_fields[name_s] = _text(value, 4000)
        clean.append({"key": key, "entry_type": etype, "fields": clean_fields})
    return clean


def dump(entries: Any) -> Dict[str, Any]:
    """Render structured entries back to BibTeX using the upstream writer."""
    if not AVAILABLE:
        return {"ok": False, "available": False, "error": f"bibtexparser not installed ({LOAD_ERROR})"}
    try:
        clean = _validate_entries(entries)
        items = []
        for item in clean:
            fields = [_Field(k, v) for k, v in item["fields"].items()]
            items.append(_Entry(item["entry_type"], item["key"], fields=fields))
        text = write_string(Library(items))
        return {"ok": True, "count": len(items), "bibtex": text}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


_AUTHOR_SPLIT = re.compile(r"\s+and\s+", re.IGNORECASE)


def _split_authors(raw: str) -> List[Dict[str, str]]:
    out: List[Dict[str, str]] = []
    for chunk in _AUTHOR_SPLIT.split(_text(raw, 4000)):
        name = chunk.strip()
        if not name:
            continue
        if "," in name:
            family, _, given = name.partition(",")
            out.append({"family": family.strip(), "given": given.strip()})
        else:
            parts = name.split()
            if len(parts) == 1:
                out.append({"family": parts[0], "given": ""})
            else:
                out.append({"family": parts[-1], "given": " ".join(parts[:-1])})
    return out


def to_csl(entries: Any) -> Dict[str, Any]:
    """Convert entries to CSL-JSON items (used by citeproc / Zotero bridges)."""
    try:
        clean = _validate_entries(entries)
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    type_map = {
        "article": "article-journal", "book": "book", "inproceedings": "paper-conference",
        "phdthesis": "thesis", "mastersthesis": "thesis", "techreport": "report",
        "misc": "article", "online": "webpage", "incollection": "chapter",
    }
    items = []
    for item in clean:
        f = item["fields"]
        year = _text(f.get("year"), 10)
        csl = {
            "id": item["key"],
            "type": type_map.get(item["entry_type"], "article"),
            "title": f.get("title", ""),
            "author": _split_authors(f.get("author", "")),
            "container-title": f.get("journal") or f.get("booktitle") or "",
            "publisher": f.get("publisher", ""),
            "DOI": f.get("doi", ""),
            "URL": f.get("url", ""),
            "issued": {"date-parts": [[int(year)]]} if year.isdigit() else {},
        }
        items.append({k: v for k, v in csl.items() if v not in ("", [], {})})
    return {"ok": True, "count": len(items), "items": items}


def search(entries: Any, query: str, fields: Optional[Iterable[str]] = None) -> Dict[str, Any]:
    """Case-insensitive substring search across entry fields (offline)."""
    try:
        clean = _validate_entries(entries)
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    needle = _text(query, 300).strip().casefold()
    if not needle:
        return {"ok": False, "error": "query is required"}
    wanted = {_text(f, 80).lower() for f in (fields or [])} or None
    hits = []
    for item in clean:
        pool = item["fields"] if wanted is None else {
            k: v for k, v in item["fields"].items() if k in wanted}
        if item["key"].casefold().find(needle) >= 0 or any(
                needle in v.casefold() for v in pool.values()):
            hits.append(item)
    return {"ok": True, "query": needle, "count": len(hits), "entries": hits}


def info() -> Dict[str, Any]:
    return {
        "number": 9,
        "name": "bibtexparser",
        "repo": REPO,
        "package": PACKAGE,
        "pinned_version": PINNED_VERSION,
        "installed_version": INSTALLED_VERSION,
        "license": LICENSE,
        "available": AVAILABLE,
        "load_error": LOAD_ERROR,
        "offline": True,
        "ops": ["parse", "dump", "to_csl", "search", "info"],
        "native_tools": ["bibtex_parse", "bibtex_dump", "bibtex_to_csl", "bibtex_info"],
        "limits": {"max_text": MAX_TEXT, "max_entries": MAX_ENTRIES, "max_fields": MAX_FIELDS},
    }


def tool_parse(text: str, max_entries: int = MAX_ENTRIES) -> Dict[str, Any]:
    return parse(text, max_entries)


def tool_dump(entries: Any) -> Dict[str, Any]:
    return dump(entries)


def tool_to_csl(entries: Any) -> Dict[str, Any]:
    return to_csl(entries)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "PACKAGE", "PINNED_VERSION", "LICENSE", "AVAILABLE",
           "INSTALLED_VERSION", "parse", "dump", "to_csl", "search", "info",
           "tool_parse", "tool_dump", "tool_to_csl", "tool_info"]
