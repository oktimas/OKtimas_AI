"""Habanero — Crossref REST API client, native OKTIMAS integration (repo #3).

Upstream: https://github.com/sckott/habanero (MIT, verified via GitHub API
2026-12-06). Upstream source is NOT copied; the pinned PyPI package
``habanero==2.9.2`` is imported and wrapped in OKTIMAS-native, auditable ops.

Design rules
    * Network is opt-in: every network op needs ``allow_network=True``; without
      it a structured refusal is returned (no silent request).
    * Parsing/formatting ops are pure and offline — they are the tested core.
    * No secrets are read, stored or returned.
    * Failures never raise into the agent loop; they return ``{"ok": False}``.
"""

from __future__ import annotations

import os
import re
from typing import Any, Dict, Iterable, List, Optional

REPO = "https://github.com/sckott/habanero"
PACKAGE = "habanero"
PINNED_VERSION = "2.9.2"
LICENSE = "MIT"
LICENSE_VERIFIED = "GitHub API license.spdx_id == MIT (checked 2026-12-06)"

try:  # optional dependency — OKTIMAS must import even when it is missing
    import habanero  # type: ignore
    from habanero import Crossref  # type: ignore

    AVAILABLE = True
    LOAD_ERROR: Optional[str] = None
    try:
        from importlib import metadata as _md

        INSTALLED_VERSION = _md.version("habanero")
    except Exception:  # pragma: no cover - metadata edge cases
        INSTALLED_VERSION = "unknown"
except BaseException as exc:  # pragma: no cover - environment dependent
    habanero = None  # type: ignore
    Crossref = None  # type: ignore
    AVAILABLE = False
    LOAD_ERROR = f"{type(exc).__name__}: {exc}"
    INSTALLED_VERSION = ""

MAX_ROWS = 100


def _clean(value: Any, limit: int = 4000) -> str:
    text = "" if value is None else str(value)
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", text).strip()
    return text[:limit]


def _mailto() -> str:
    """Polite-pool contact from env; never logs or returns it elsewhere."""
    return _clean(os.getenv("OKTIMAS_CROSSREF_MAILTO", ""), 200)


def _client() -> Any:
    if not AVAILABLE:
        raise RuntimeError(f"habanero not installed ({LOAD_ERROR})")
    mailto = _mailto()
    kwargs = {"mailto": mailto} if mailto else {}
    return Crossref(**kwargs)


def parse_work(item: Dict[str, Any]) -> Dict[str, Any]:
    """Normalise one Crossref ``work`` message into a compact OKTIMAS record."""
    if not isinstance(item, dict):
        raise ValueError("Crossref work must be a mapping")
    authors: List[Dict[str, str]] = []
    for raw in item.get("author") or []:
        if not isinstance(raw, dict):
            continue
        family = _clean(raw.get("family"), 200)
        given = _clean(raw.get("given"), 200)
        name = _clean(raw.get("name"), 200)
        if family or given:
            authors.append({"family": family, "given": given,
                            "name": (f"{given} {family}".strip() or name)})
        elif name:
            authors.append({"family": "", "given": "", "name": name})
    year = ""
    for key in ("published-print", "published-online", "issued", "created"):
        block = item.get(key)
        parts = (block or {}).get("date-parts") if isinstance(block, dict) else None
        if parts and parts[0]:
            year = _clean(parts[0][0], 8)
            break
    titles = item.get("title")
    if isinstance(titles, list) and titles:
        title = _clean(titles[0], 1000)
    elif isinstance(titles, str):
        title = _clean(titles, 1000)
    else:
        title = ""
    containers = item.get("container-title")
    if isinstance(containers, list) and containers:
        container = _clean(containers[0], 500)
    elif isinstance(containers, str):
        container = _clean(containers, 500)
    else:
        container = ""
    return {
        "doi": _clean(item.get("DOI"), 300),
        "title": title,
        "authors": authors,
        "year": year,
        "container": container,
        "publisher": _clean(item.get("publisher"), 300),
        "type": _clean(item.get("type"), 80),
        "cited_by": int(item.get("is-referenced-by-count") or 0),
        "url": _clean(item.get("URL"), 600),
        "abstract": _clean(item.get("abstract"), 2000),
    }


def _initials(given: str) -> str:
    parts = re.findall(r"[A-Za-z\u00c0-\u024f]+", given)
    return " ".join(p[0].upper() + "." for p in parts)


def format_citation(work: Dict[str, Any], style: str = "apa") -> Dict[str, Any]:
    """Offline citation formatter. Styles: apa (default) and ieee."""
    if not isinstance(work, dict):
        raise ValueError("work must be a mapping")
    authors = [a for a in (work.get("authors") or []) if isinstance(a, dict)]
    names_apa: List[str] = []
    names_ieee: List[str] = []
    for a in authors:
        family, given = _clean(a.get("family"), 120), _clean(a.get("given"), 120)
        if family and given:
            names_apa.append(f"{family}, {_initials(given)}")
            names_ieee.append(f"{_initials(given)} {family}")
        elif family or given:
            names_apa.append(family or given)
            names_ieee.append(family or given)
        else:
            full = _clean(a.get("name"), 200)
            if full:
                names_apa.append(full)
                names_ieee.append(full)
    year = _clean(work.get("year"), 10) or "n.d."
    title = _clean(work.get("title"), 1000) or "Untitled"
    container = _clean(work.get("container"), 500)
    doi = _clean(work.get("doi"), 300)
    key = style.strip().lower()
    if key == "ieee":
        who = ", ".join(names_ieee) if names_ieee else "Anon."
        text = f'{who}, "{title},"'
        if container:
            text += f" {container},"
        text += f" {year}."
        if doi:
            text += f" doi: {doi}."
    else:
        if not names_apa:
            who = "Anon."
        elif len(names_apa) == 1:
            who = names_apa[0]
        elif len(names_apa) <= 20:
            who = ", ".join(names_apa[:-1]) + ", & " + names_apa[-1]
        else:
            who = ", ".join(names_apa[:19]) + ", ... " + names_apa[-1]
        text = f"{who} ({year}). {title}."
        if container:
            text += f" {container}."
        if doi:
            text += f" https://doi.org/{doi}"
    return {"ok": True, "style": key or "apa", "citation": _clean(text, 2000), "doi": doi}


def to_bibtex(work: Dict[str, Any], key: Optional[str] = None) -> Dict[str, Any]:
    """Offline BibTeX entry generator (deterministic, no network)."""
    if not isinstance(work, dict):
        raise ValueError("work must be a mapping")
    doi = _clean(work.get("doi"), 300)
    first = (work.get("authors") or [{}])[0] if work.get("authors") else {}
    family = _clean(first.get("family") if isinstance(first, dict) else "", 80)
    year = _clean(work.get("year"), 10)
    cite_key = _clean(key, 120) or (
        f"{re.sub(r'[^A-Za-z0-9]', '', family) or 'anon'}{year or ''}"
        f"{doi.split('/')[-1][:12] if doi else ''}"
    )
    authors = " and ".join(
        _clean(a.get("name"), 200) or f"{_clean(a.get('family'), 120)}, {_clean(a.get('given'), 120)}".strip(", ")
        for a in (work.get("authors") or []) if isinstance(a, dict)
    )
    fields = {
        "title": _clean(work.get("title"), 1000),
        "author": authors,
        "journal": _clean(work.get("container"), 500),
        "year": year,
        "doi": doi,
        "publisher": _clean(work.get("publisher"), 300),
    }
    body = ",\n".join(f"  {k} = {{{v}}}" for k, v in fields.items() if v)
    entry = f"@article{{{cite_key},\n{body}\n}}" if body else f"@misc{{{cite_key}}}"
    return {"ok": True, "key": cite_key, "bibtex": entry}


def _simplify(response: Any) -> Dict[str, Any]:
    if not isinstance(response, dict):
        raise ValueError("unexpected Crossref response type")
    message = response.get("message") or {}
    items = message.get("items") or []
    works = [parse_work(i) for i in items if isinstance(i, dict)]
    return {
        "ok": True,
        "total": int(message.get("total-results") or len(works)),
        "returned": len(works),
        "works": works,
    }


def search(
    query: str,
    rows: int = 10,
    *,
    allow_network: bool = False,
    client: Any = None,
) -> Dict[str, Any]:
    """Crossref bibliographic search. Network requires explicit opt-in."""
    text = _clean(query, 500)
    if len(text) < 2:
        return {"ok": False, "error": "query must be at least 2 characters"}
    if not allow_network:
        return {
            "ok": False,
            "error": "network disabled: pass allow_network=True (user-approved) to call Crossref",
            "hint": "offline ops: parse_work, format_citation, to_bibtex",
        }
    limit = max(1, min(int(rows or 10), MAX_ROWS))
    try:
        response = (client or _client()).works(query=text, rows=limit)
        return _simplify(response)
    except Exception as exc:  # honest failure payload
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}", "query": text}


def get_work(doi: str, *, allow_network: bool = False, client: Any = None) -> Dict[str, Any]:
    """Fetch one work by DOI. Network requires explicit opt-in."""
    ident = _clean(doi, 300)
    if not ident:
        return {"ok": False, "error": "doi is required"}
    if not allow_network:
        return {
            "ok": False,
            "error": "network disabled: pass allow_network=True (user-approved) to call Crossref",
        }
    try:
        response = (client or _client()).works(ids=ident)
        result = _simplify(response)
        if result["works"]:
            result["work"] = result["works"][0]
        return result
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}", "doi": ident}


def info() -> Dict[str, Any]:
    """Discovery payload: versions, license, ops, network policy. No secrets."""
    return {
        "number": 3,
        "name": "habanero",
        "repo": REPO,
        "package": PACKAGE,
        "pinned_version": PINNED_VERSION,
        "installed_version": INSTALLED_VERSION,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": AVAILABLE,
        "load_error": LOAD_ERROR,
        "network_policy": "opt-in per call via allow_network=True; no hidden requests",
        "ops": ["search", "get_work", "parse_work", "format_citation", "to_bibtex", "info"],
        "native_tools": [
            "habanero_search", "habanero_work", "habanero_cite", "habanero_info",
        ],
        "politeness": "set OKTIMAS_CROSSREF_MAILTO for the Crossref polite pool",
    }


# --------------------------------------------------------------------------- #
# tool adapters (registry contract: never raise; return structured data)
# --------------------------------------------------------------------------- #
def tool_search(query: str, rows: int = 10, allow_network: bool = False) -> Dict[str, Any]:
    return search(query, rows, allow_network=allow_network)


def tool_work(doi: str, allow_network: bool = False) -> Dict[str, Any]:
    return get_work(doi, allow_network=allow_network)


def tool_cite(
    doi: str = "",
    title: str = "",
    authors: Optional[Iterable[Dict[str, str]]] = None,
    year: str = "",
    container: str = "",
    style: str = "apa",
    bibtex: bool = False,
) -> Dict[str, Any]:
    """Format a citation from caller-supplied fields (offline, deterministic)."""
    work = {
        "doi": doi,
        "title": title,
        "authors": list(authors or []),
        "year": year,
        "container": container,
    }
    if bibtex:
        return to_bibtex(work)
    return format_citation(work, style=style)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = [
    "REPO", "PACKAGE", "PINNED_VERSION", "LICENSE", "AVAILABLE", "LOAD_ERROR",
    "INSTALLED_VERSION", "parse_work", "format_citation", "to_bibtex",
    "search", "get_work", "info", "tool_search", "tool_work", "tool_cite", "tool_info",
]
