"""metapub — PubMed / NCBI metadata, native OKTIMAS integration (repo #5).

Upstream: https://github.com/metapub/metapub (Apache-2.0, verified via GitHub
API 2026-12-06). Source is NOT vendored; the installed PyPI package
``metapub==0.7.5`` is wrapped in auditable OKTIMAS ops.

Ops
    parse_pmid_list(text)        "123, 456\\n789" -> [123, 456, 789] (offline)
    chunk_pmids(pmids, size)     NCBI-safe batches (offline)
    normalize_article(data)      article.to_dict() -> compact record (offline)
    format_citation(record)      APA/IEEE-style text (offline)
    fetch_article(pmid)          live NCBI eutils (opt-in)
    fetch_many(pmids)            batched live fetch (opt-in)
    info()

Safety
    * Network is opt-in per call (``allow_network=True``); no hidden requests.
    * NCBI_API_KEY / OKTIMAS_CROSSREF_MAILTO are read from env only, never logged.
    * Errors return ``{"ok": False, "error": ...}``; nothing raises into the loop.
"""

from __future__ import annotations

import os
import re
from typing import Any, Dict, Iterable, List, Optional

REPO = "https://github.com/metapub/metapub"
PACKAGE = "metapub"
PINNED_VERSION = "0.7.5"
LICENSE = "Apache-2.0"
LICENSE_VERIFIED = "GitHub API license.spdx_id == Apache-2.0 (2026-12-06)"
MAX_PMIDS = 500
DEFAULT_BATCH = 200

try:  # optional dependency
    import metapub  # type: ignore
    from metapub import PubMedFetcher  # type: ignore

    AVAILABLE = True
    LOAD_ERROR: Optional[str] = None
    try:
        from importlib import metadata as _md

        INSTALLED_VERSION = _md.version("metapub")
    except Exception:
        INSTALLED_VERSION = getattr(metapub, "__version__", "unknown")
except BaseException as exc:  # pragma: no cover
    metapub = None  # type: ignore
    PubMedFetcher = None  # type: ignore
    AVAILABLE = False
    LOAD_ERROR = f"{type(exc).__name__}: {exc}"
    INSTALLED_VERSION = ""


def _text(value: Any, limit: int = 4000) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def parse_pmid_list(text: str, limit: int = MAX_PMIDS) -> Dict[str, Any]:
    """Parse arbitrary PMID text into unique positive integers (offline)."""
    if not isinstance(text, str):
        return {"ok": False, "error": "text must be a string"}
    found: List[int] = []
    seen = set()
    for token in re.split(r"[^0-9]+", text):
        if not token:
            continue
        value = int(token)
        if value <= 0 or value in seen:
            continue
        seen.add(value)
        found.append(value)
        if len(found) >= max(1, min(int(limit), MAX_PMIDS)):
            break
    return {"ok": True, "count": len(found), "pmids": found}


def chunk_pmids(pmids: Iterable[Any], size: int = DEFAULT_BATCH) -> Dict[str, Any]:
    """Split PMIDs into NCBI-friendly batches (offline, deterministic)."""
    out: List[List[int]] = []
    batch_size = max(1, min(int(size or DEFAULT_BATCH), MAX_PMIDS))
    current: List[int] = []
    for raw in pmids or []:
        try:
            value = int(raw)
        except Exception:
            return {"ok": False, "error": f"invalid PMID: {raw!r}"}
        if value <= 0:
            return {"ok": False, "error": f"invalid PMID: {raw!r}"}
        current.append(value)
        if len(current) >= batch_size:
            out.append(current)
            current = []
    if current:
        out.append(current)
    return {"ok": True, "batches": out, "batch_size": batch_size, "count": sum(map(len, out))}


def normalize_article(data: Any) -> Dict[str, Any]:
    """Convert a metapub article (or its to_dict()) into a compact record."""
    if hasattr(data, "to_dict"):
        try:
            data = data.to_dict()
        except Exception as exc:
            raise ValueError(f"article.to_dict() failed: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError("article data must be a mapping")
    authors = []
    raw_authors = data.get("authors") or []
    if isinstance(raw_authors, str):
        raw_authors = [raw_authors]
    for item in raw_authors:
        if isinstance(item, dict):
            authors.append({
                "name": _text(item.get("name") or item.get("full_name"), 200),
                "last": _text(item.get("last") or item.get("last_name"), 120),
                "first": _text(item.get("first") or item.get("first_name"), 120),
            })
        else:
            authors.append({"name": _text(item, 200), "last": "", "first": ""})
    raw_year = data.get("year") or data.get("pubdate") or ""
    year_match = re.search(r"(19|20)\d{2}", str(raw_year))
    return {
        "pmid": _text(data.get("pmid"), 20),
        "title": _text(data.get("title"), 1000),
        "journal": _text(data.get("journal"), 300),
        "year": year_match.group(0) if year_match else "",
        "volume": _text(data.get("volume"), 20),
        "issue": _text(data.get("issue"), 20),
        "pages": _text(data.get("pages"), 40),
        "doi": _text(data.get("doi"), 300),
        "authors": authors,
        "abstract": _text(data.get("abstract"), 4000),
    }


def format_citation(article: Dict[str, Any], style: str = "apa") -> Dict[str, Any]:
    """Offline APA/IEEE citation text from a normalized article record."""
    if not isinstance(article, dict):
        raise ValueError("article must be a mapping")
    authors = [a for a in (article.get("authors") or []) if isinstance(a, dict)]
    apa: List[str] = []
    ieee: List[str] = []
    for a in authors:
        last, first = _text(a.get("last"), 120), _text(a.get("first"), 120)
        if not last:
            full = _text(a.get("name"), 200)
            last, first = (full, "") if full else ("", "")
        if not last:
            continue
        initials = " ".join(p[0].upper() + "." for p in re.findall(r"[A-Za-z]+", first))
        apa.append(f"{last}, {initials}" if initials else last)
        ieee.append(f"{initials} {last}".strip())
    year = _text(article.get("year"), 10) or "n.d."
    title = _text(article.get("title"), 1000) or "Untitled"
    journal = _text(article.get("journal"), 300)
    volume = _text(article.get("volume"), 20)
    pages = _text(article.get("pages"), 40)
    doi = _text(article.get("doi"), 300)
    key = (style or "apa").strip().lower()
    if key == "ieee":
        who = ", ".join(ieee) if ieee else "Anon."
        text = f'{who}, "{title}," {journal or ""}, {year}'
        if pages:
            text += f", pp. {pages}"
        text += "."
        if doi:
            text += f" doi: {doi}."
    else:
        if not apa:
            who = "Anon."
        elif len(apa) == 1:
            who = apa[0]
        else:
            who = ", ".join(apa[:-1]) + ", & " + apa[-1]
        text = f"{who} ({year}). {title}."
        if journal:
            text += f" {journal}"
            if volume:
                text += f", {volume}"
            if pages:
                text += f", {pages}"
            text += "."
        if doi:
            text += f" https://doi.org/{doi}"
    return {"ok": True, "style": key or "apa", "citation": _text(text, 2000)}


def _fetcher() -> Any:
    if not AVAILABLE:
        raise RuntimeError(f"metapub not installed ({LOAD_ERROR})")
    return PubMedFetcher()


def fetch_article(pmid: Any, *, allow_network: bool = False, fetcher: Any = None) -> Dict[str, Any]:
    """Fetch one PubMed article record via NCBI eutils (network opt-in)."""
    try:
        value = int(pmid)
    except Exception:
        return {"ok": False, "error": "pmid must be an integer"}
    if value <= 0:
        return {"ok": False, "error": "pmid must be positive"}
    if not allow_network:
        return {"ok": False, "pmid": value,
                "error": "network disabled: pass allow_network=True (user-approved) to call NCBI"}
    try:
        article = (fetcher or _fetcher()).article_by_pmid(str(value))
        record = normalize_article(article)
        record.update({"ok": True, "source": "NCBI eutils via metapub"})
        return record
    except Exception as exc:
        return {"ok": False, "pmid": value, "error": f"{type(exc).__name__}: {exc}"}


def fetch_many(pmids: Iterable[Any], *, allow_network: bool = False,
               fetcher: Any = None, batch_size: int = DEFAULT_BATCH) -> Dict[str, Any]:
    """Batched PubMed fetch with explicit network gate and honest partial errors."""
    chunks = chunk_pmids(pmids, batch_size)
    if not chunks["ok"]:
        return chunks
    if not allow_network:
        return {"ok": False, "error": "network disabled: pass allow_network=True (user-approved)",
                "planned_batches": len(chunks["batches"]), "planned_count": chunks["count"]}
    client = fetcher or _fetcher()
    records, errors = [], []
    for batch in chunks["batches"]:
        try:
            for pmid in batch:
                article = client.article_by_pmid(str(pmid))
                records.append(normalize_article(article))
        except Exception as exc:
            errors.append({"batch": batch[:5], "error": f"{type(exc).__name__}: {exc}"})
    return {"ok": True, "fetched": len(records), "errors": errors, "articles": records}


def info() -> Dict[str, Any]:
    return {
        "number": 5,
        "name": "metapub",
        "repo": REPO,
        "package": PACKAGE,
        "pinned_version": PINNED_VERSION,
        "installed_version": INSTALLED_VERSION,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": AVAILABLE,
        "load_error": LOAD_ERROR,
        "network_policy": "opt-in per call via allow_network=True",
        "env_optional": ["NCBI_API_KEY", "OKTIMAS_CROSSREF_MAILTO"],
        "env_present": {k: bool(os.getenv(k)) for k in ("NCBI_API_KEY", "OKTIMAS_CROSSREF_MAILTO")},
        "ops": ["parse_pmid_list", "chunk_pmids", "normalize_article",
                "format_citation", "fetch_article", "fetch_many", "info"],
        "native_tools": ["metapub_parse", "metapub_chunk", "metapub_cite",
                         "metapub_fetch", "metapub_info"],
        "limits": {"max_pmids": MAX_PMIDS, "default_batch": DEFAULT_BATCH},
    }


def tool_parse(text: str, limit: int = MAX_PMIDS) -> Dict[str, Any]:
    return parse_pmid_list(text, limit)


def tool_chunk(pmids: Iterable[Any], size: int = DEFAULT_BATCH) -> Dict[str, Any]:
    return chunk_pmids(pmids, size)


def tool_cite(article: Any, style: str = "apa") -> Dict[str, Any]:
    if isinstance(article, dict):
        return format_citation(article, style)
    return {"ok": False, "error": "article must be a mapping"}


def tool_fetch(pmid: Any, allow_network: bool = False) -> Dict[str, Any]:
    return fetch_article(pmid, allow_network=allow_network)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "PACKAGE", "PINNED_VERSION", "LICENSE", "AVAILABLE",
           "INSTALLED_VERSION", "parse_pmid_list", "chunk_pmids", "normalize_article",
           "format_citation", "fetch_article", "fetch_many", "info",
           "tool_parse", "tool_chunk", "tool_cite", "tool_fetch", "tool_info"]
