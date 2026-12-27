"""Better BibTeX — citation keys & BibTeX entries (600-list #230).

Upstream: https://github.com/retorquere/zotero-better-bibtex
License: **MIT** (verified via GitHub API 2026-12-10). No upstream code is
copied; this module independently implements the public BBT citekey style and
BibTeX entry shape.

Ops (offline, deterministic)
    citekey(item)               BBT-style key, e.g. "ali2010"
    assign_keys(items)          unique keys with a/b/c disambiguation
    bibtex_entry(item, key)     minimal BibTeX entry (escaped fields)
    info()
"""

from __future__ import annotations

import re
import unicodedata
from typing import Any, Dict, List

REPO = "https://github.com/retorquere/zotero-better-bibtex"
LICENSE = "MIT"
LICENSE_VERIFIED = "GitHub API license.spdx_id == MIT (2026-12-10)"
MAX_ITEMS = 2_000
TYPE_MAP = {
    "journalarticle": "article", "article": "article", "book": "book",
    "booksection": "incollection", "conferencepaper": "inproceedings",
    "thesis": "phdthesis", "report": "techreport", "manuscript": "unpublished",
    "webpage": "misc", "preprint": "misc",
}


def _text(value: Any, limit: int = 500) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def _ascii_key(text: str, limit: int = 24) -> str:
    folded = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    cleaned = re.sub(r"[^A-Za-z0-9]+", "", folded).lower()
    return cleaned[:limit]


def _first_author_lastname(item: Dict[str, Any]) -> str:
    creators = item.get("creators") or []
    for creator in creators:
        if isinstance(creator, dict):
            last = _text(creator.get("lastName") or creator.get("name"), 200)
            if last:
                return last
    return ""


def citekey(item: Any, suffix: str = "") -> Dict[str, Any]:
    """Build a BBT-style citekey: lowercased first-author surname + year."""
    if not isinstance(item, dict):
        return {"ok": False, "error": "item must be a mapping"}
    surname = _first_author_lastname(item)
    year = _text(item.get("year"), 6)
    if not year:
        match = re.search(r"(\d{4})", _text(item.get("date"), 60))
        year = match.group(1) if match else ""
    title = _text(item.get("title"), 300)
    if surname:
        base = _ascii_key(surname)
    elif title:
        base = _ascii_key(title)
    else:
        base = "anon"
    if not base:
        base = "anon"
    key = f"{base}{year}{_ascii_key(suffix, 4)}"
    return {"ok": True, "key": key, "base": base, "year": year}


def assign_keys(items: Any) -> Dict[str, Any]:
    """Assign unique citekeys to items, adding a/b/c on collisions (offline)."""
    if not isinstance(items, (list, tuple)):
        return {"ok": False, "error": "items must be a list"}
    used: Dict[str, int] = {}
    rows: List[Dict[str, Any]] = []
    for index, item in enumerate(list(items)[:MAX_ITEMS]):
        if not isinstance(item, dict):
            continue
        out = citekey(item)
        if not out.get("ok"):
            continue
        base = out["key"]
        count = used.get(base, 0)
        used[base] = count + 1
        if count:
            suffix = chr(ord("a") + min(count - 1, 25))
            key = base + suffix
        else:
            key = base
        rows.append({"index": index, "key": key,
                     "title": _text(item.get("title"), 300)})
    return {"ok": True, "count": len(rows), "keys": rows}


def _esc(value: Any) -> str:
    text = _text(value, 2000)
    text = text.replace("\\", r"\textbackslash{}").replace("{", r"\{").replace("}", r"\}")
    text = text.replace("&", r"\&").replace("%", r"\%").replace("$", r"\$")
    text = text.replace("#", r"\#").replace("_", r"\_")
    return text


def bibtex_entry(item: Any, key: str = "") -> Dict[str, Any]:
    """Build a minimal BibTeX entry from a Zotero-like item (offline)."""
    if not isinstance(item, dict):
        return {"ok": False, "error": "item must be a mapping"}
    wanted = _text(key, 60) or citekey(item).get("key") or "anon"
    kind = TYPE_MAP.get(_text(item.get("itemType") or item.get("item_type"), 60).lower(), "misc")
    authors = []
    for creator in item.get("creators") or []:
        if isinstance(creator, dict):
            last = _text(creator.get("lastName"), 120)
            first = _text(creator.get("firstName"), 120)
            if last:
                authors.append(f"{last}, {first}".strip(", "))
            elif creator.get("name"):
                authors.append(_text(creator["name"], 200))
    fields: List[str] = []
    title = _text(item.get("title"), 500)
    if title:
        fields.append(f"  title = {{{_esc(title)}}}")
    if authors:
        fields.append("  author = {" + " and ".join(_esc(a) for a in authors) + "}")
    year = citekey(item).get("year") or ""
    if year:
        fields.append(f"  year = {{{year}}}")
    journal = _text(item.get("publicationTitle") or item.get("bookTitle") or
                    item.get("publication"), 300)
    if journal:
        field = "booktitle" if kind == "incollection" else "journal"
        fields.append(f"  {field} = {{{_esc(journal)}}}")
    doi = _text(item.get("DOI"), 200)
    if doi:
        fields.append(f"  doi = {{{_esc(doi)}}}")
    if not fields:
        return {"ok": False, "error": "item has no usable fields"}
    body = ",\n".join(fields)
    return {"ok": True, "key": wanted, "entry": f"@{kind}{{{wanted},\n{body}\n}}\n"}


def info() -> Dict[str, Any]:
    return {
        "number": 230,
        "name": "Better BibTeX",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["citekey", "assign_keys", "bibtex_entry", "info"],
        "native_tools": ["bbt_key", "bbt_keys", "bbt_entry", "bbt_info"],
        "note": "independent citekey/BibTeX implementation; MIT code not copied",
    }


def tool_key(item: Any) -> Dict[str, Any]:
    return citekey(item)


def tool_keys(items: Any) -> Dict[str, Any]:
    return assign_keys(items)


def tool_entry(item: Any, key: str = "") -> Dict[str, Any]:
    return bibtex_entry(item, key)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "citekey", "assign_keys", "bibtex_entry", "info",
           "tool_key", "tool_keys", "tool_entry", "tool_info"]
