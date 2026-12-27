"""AnyStyle — citation reference parsing (600-list #235).

Upstream: https://github.com/inukshuk/anystyle (list slug anystyle-parser; repo
renamed, verified via GitHub API 2026-12-19).
License: **NOASSERTION on GitHub API** (custom AnyStyle license). No Ruby code is
copied; this module is an independent heuristic parser for common **bibliography
reference strings** (APA-ish patterns) producing structured fields.

Ops (offline, deterministic)
    parse_reference(text)    one reference string -> authors/year/title/venue/pages/doi
    parse_many(text)         numbered/bulleted bibliography block -> list
    info()

Honesty: heuristic parser — it returns `confidence` and marks fields it could
not find as "" (never invents values).
"""

from __future__ import annotations

import re
from typing import Any, Dict, List

REPO = "https://github.com/inukshuk/anystyle"
LICENSE = "NOASSERTION (custom AnyStyle license)"
LICENSE_VERIFIED = "GitHub API NOASSERTION 2026-12-19; independent heuristic parser"
DOI_RE = re.compile(r"\b(10\.\d{4,9}/[^\s\"<>]+)", re.I)
YEAR_RE = re.compile(r"\((\d{4})[a-z]?\)|,\s*(\d{4})[a-z]?\.")
VOL_ISSUE_RE = re.compile(r"(\d+)\s*\((\d+)\)\s*[,:]\s*([0-9]+\s*[-–]\s*[0-9]+|[0-9]+)")
PAGES_RE = re.compile(r"(?:pp?\.\s*)([0-9]+\s*[-–]\s*[0-9]+|[0-9]+)")


def _text(value: Any, limit: int = 800) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"\s+", " ", s)
    return s.strip()[:limit]


def parse_reference(payload: str) -> Dict[str, Any]:
    """Parse one bibliography reference into structured fields (offline)."""
    if not isinstance(payload, str):
        return {"ok": False, "error": "payload must be a string"}
    raw = _text(payload, 2000)
    if not raw:
        return {"ok": False, "error": "empty reference"}
    text = raw
    doi = ""
    match = DOI_RE.search(text)
    if match:
        doi = match.group(1).rstrip(".,;")
        text = text[:match.start()].strip()
    year = ""
    year_match = YEAR_RE.search(text)
    if year_match:
        year = year_match.group(1) or year_match.group(2) or ""
    cut = year_match.end() if year_match else 0
    head = text[:year_match.start()] if year_match else ""
    tail = text[cut:].lstrip(" .") if year_match else text
    volume = issue = pages = ""
    venue = ""
    title = tail
    vol_match = VOL_ISSUE_RE.search(tail)
    if vol_match:
        volume, issue, pages = vol_match.group(1), vol_match.group(2), vol_match.group(3)
        venue = tail[:vol_match.start()].strip(" ,.")
        title = tail[:vol_match.start()]
        # the title is before the venue: split on the last sentence boundary
        pieces = re.split(r"(?<=[.?!])\s+", title.strip())
        if len(pieces) >= 2:
            title = " ".join(pieces[:-1]).strip(" .,")
            venue = pieces[-1].strip(" .,")
        else:
            title = ""
    else:
        pages_match = PAGES_RE.search(tail)
        if pages_match:
            pages = pages_match.group(1)
            chunk = tail[:pages_match.start()].strip(" ,.")
            pieces = re.split(r"(?<=[.?!])\s+", chunk)
            if len(pieces) >= 2:
                title = " ".join(pieces[:-1]).strip(" .,")
                venue = pieces[-1].strip(" .,")
            else:
                title = chunk
                venue = ""
    if not title or title == tail:
        # fall back: first sentence after year is the title
        pieces = re.split(r"(?<=[.?!])\s+", tail.strip())
        if pieces and pieces[0]:
            title = pieces[0].strip(" .")
    authors: List[str] = []
    head_clean = head.strip(" ;,")
    if head_clean:
        for chunk in re.split(r"\s*(?:;|&|\band\b)\s*", head_clean):
            name = chunk.strip(" ,;")
            if name:
                authors.append(name[:120])
    found = sum(1 for value in (authors, year, title, venue, volume, issue, pages, doi) if value)
    return {"ok": True, "reference": {
        "raw": raw, "authors": authors[:20], "year": year,
        "title": _text(title, 400), "venue": _text(venue, 300),
        "volume": volume, "issue": issue, "pages": pages, "doi": doi,
    }, "confidence": round(found / 8.0, 2)}


def parse_many(payload: str) -> Dict[str, Any]:
    """Parse a bibliography block (numbered or one-per-line) (offline)."""
    if not isinstance(payload, str):
        return {"ok": False, "error": "payload must be a string"}
    lines: List[str] = []
    for raw in payload.replace("\r\n", "\n").split("\n"):
        line = raw.strip()
        if not line:
            continue
        line = re.sub(r"^\s*(?:\d+[.)]|[-*•])\s*", "", line)
        lines.append(line)
    refs: List[Dict[str, Any]] = []
    for line in lines[:500]:
        out = parse_reference(line)
        if out.get("ok"):
            refs.append(out)
    if not refs:
        return {"ok": False, "error": "no parsable references"}
    return {"ok": True, "count": len(refs), "references": refs}


def info() -> Dict[str, Any]:
    return {
        "number": 235,
        "name": "AnyStyle (reference parser)",
        "repo": REPO,
        "list_url": "https://github.com/inukshuk/anystyle-parser (redirects to anystyle)",
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["parse_reference", "parse_many", "info"],
        "native_tools": ["anystyle_ref", "anystyle_many", "anystyle_info"],
        "note": "independent heuristic citation parser; no Ruby code copied",
    }


def tool_ref(payload: str) -> Dict[str, Any]:
    return parse_reference(payload)


def tool_many(payload: str) -> Dict[str, Any]:
    return parse_many(payload)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "parse_reference", "parse_many", "info",
           "tool_ref", "tool_many", "tool_info"]
