"""semanticscholar — S2 research graph, native OKTIMAS integration (repo #8).

Upstream: https://github.com/danielnsilva/semanticscholar (MIT, verified via
GitHub API 2026-12-06). Source is NOT vendored; installed PyPI package
``semanticscholar==0.12.0`` is wrapped in honest, auditable OKTIMAS ops.

Ops
    normalize_paper(data)        dict/Paper -> compact record (offline)
    rank_papers(papers, key)     citation/recency ranking (offline)
    to_csl(records)              CSL-JSON bridge for citeproc/Zotero (offline)
    get_paper(paper_id)          live S2 API (opt-in)
    search(query, limit)         live S2 search (opt-in)
    info()

Safety
    * Network opt-in per call: ``allow_network=True``.
    * ``S2_API_KEY`` env optional; key never logged/returned.
    * Errors -> ``{"ok": False, "error": ...}``; never raise into the agent loop.
"""

from __future__ import annotations

import os
import re
from typing import Any, Dict, Iterable, List, Optional

REPO = "https://github.com/danielnsilva/semanticscholar"
PACKAGE = "semanticscholar"
PINNED_VERSION = "0.12.0"
LICENSE = "MIT"
LICENSE_VERIFIED = "GitHub API license.spdx_id == MIT (2026-12-06)"
MAX_LIMIT = 100

try:  # optional dependency
    import semanticscholar  # type: ignore
    from semanticscholar import SemanticScholar  # type: ignore

    AVAILABLE = True
    LOAD_ERROR: Optional[str] = None
    try:
        from importlib import metadata as _md

        INSTALLED_VERSION = _md.version("semanticscholar")
    except Exception:
        INSTALLED_VERSION = "unknown"
except BaseException as exc:  # pragma: no cover
    semanticscholar = None  # type: ignore
    SemanticScholar = None  # type: ignore
    AVAILABLE = False
    LOAD_ERROR = f"{type(exc).__name__}: {exc}"
    INSTALLED_VERSION = ""


def _text(value: Any, limit: int = 4000) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def _get(data: Any, *names: str, default: Any = None) -> Any:
    for name in names:
        if isinstance(data, dict) and name in data:
            return data[name]
        if hasattr(data, name):
            return getattr(data, name)
    return default


def normalize_paper(data: Any) -> Dict[str, Any]:
    """Normalise an S2 paper (dict or Paper object) into a compact record."""
    if isinstance(data, (str, bytes, int, float, list, tuple)) or data is None:
        raise ValueError("paper must be a mapping or a semanticscholar Paper")
    if not isinstance(data, dict) and not (hasattr(data, "paperId") or hasattr(data, "paper_id")):
        raise ValueError("paper must be a mapping or a semanticscholar Paper")
    authors: List[Dict[str, str]] = []
    for raw in _get(data, "authors", default=None) or []:
        if isinstance(raw, dict):
            authors.append({"id": _text(raw.get("authorId"), 40),
                            "name": _text(raw.get("name"), 200)})
        elif hasattr(raw, "name"):
            authors.append({"id": _text(getattr(raw, "authorId", ""), 40),
                            "name": _text(raw.name, 200)})
        else:
            authors.append({"id": "", "name": _text(raw, 200)})
    ext = _get(data, "externalIds", default=None) or {}
    doi = ""
    if isinstance(ext, dict):
        doi = _text(ext.get("DOI"), 300)
    elif ext:
        doi = ""
    year = _get(data, "year", default="")
    try:
        year_i = int(year) if year not in (None, "") else 0
    except Exception:
        year_i = 0
    try:
        cites = int(_get(data, "citationCount", default=0) or 0)
    except Exception:
        cites = 0
    return {
        "paper_id": _text(_get(data, "paperId", default=""), 80),
        "title": _text(_get(data, "title", default=""), 1000),
        "authors": authors,
        "year": year_i,
        "venue": _text(_get(data, "venue", default=""), 300),
        "citation_count": cites,
        "reference_count": int(_get(data, "referenceCount", default=0) or 0),
        "doi": doi,
        "url": _text(_get(data, "url", default=""), 600),
        "abstract": _text(_get(data, "abstract", default=""), 4000),
        "fields_of_study": [_text(x, 120) for x in (_get(data, "fieldsOfStudy", default=None) or [])][:20],
    }


def rank_papers(papers: Iterable[Any], key: str = "citations", limit: int = 20) -> Dict[str, Any]:
    """Deterministic ranking by citations or recency (offline)."""
    records = []
    for item in papers or []:
        try:
            records.append(normalize_paper(item))
        except Exception:
            continue
    sort_key = (key or "citations").strip().lower()
    if sort_key in ("year", "recent", "recency"):
        records.sort(key=lambda r: (-r["year"], -r["citation_count"], r["paper_id"]))
        used = "year"
    else:
        records.sort(key=lambda r: (-r["citation_count"], -r["year"], r["paper_id"]))
        used = "citations"
    cap = max(1, min(int(limit or 20), 200))
    return {"ok": True, "key": used, "count": len(records), "papers": records[:cap]}


def to_csl(records: Iterable[Any]) -> Dict[str, Any]:
    """Convert normalized papers to CSL-JSON items (offline bridge)."""
    items = []
    for item in records or []:
        if isinstance(item, dict) and "paper_id" in item and "citation_count" in item:
            rec = item  # already normalized — idempotent pass-through
        else:
            try:
                rec = normalize_paper(item)
            except Exception:
                continue
        csl = {
            "id": rec["paper_id"] or rec["title"],
            "type": "article-journal",
            "title": rec["title"],
            "author": [{"literal": a["name"]} for a in rec["authors"] if a.get("name")],
            "container-title": rec["venue"],
            "DOI": rec["doi"],
            "URL": rec["url"],
            "issued": {"date-parts": [[rec["year"]]]} if rec["year"] else {},
        }
        items.append({k: v for k, v in csl.items() if v not in ("", [], {})})
    return {"ok": True, "count": len(items), "items": items}


def _client() -> Any:
    if not AVAILABLE:
        raise RuntimeError(f"semanticscholar not installed ({LOAD_ERROR})")
    return SemanticScholar(api_key=os.getenv("S2_API_KEY") or None, timeout=30)


def get_paper(paper_id: str, *, allow_network: bool = False, client: Any = None) -> Dict[str, Any]:
    """Fetch one paper by S2 id / DOI:... / arXiv:... (network opt-in)."""
    ident = _text(paper_id, 200)
    if not ident:
        return {"ok": False, "error": "paper_id is required"}
    if not allow_network:
        return {"ok": False, "paper_id": ident,
                "error": "network disabled: pass allow_network=True (user-approved) to call Semantic Scholar"}
    try:
        paper = (client or _client()).get_paper(ident)
        record = normalize_paper(paper)
        record["ok"] = True
        return record
    except Exception as exc:
        return {"ok": False, "paper_id": ident, "error": f"{type(exc).__name__}: {exc}"}


def search(query: str, limit: int = 10, *, allow_network: bool = False,
           client: Any = None) -> Dict[str, Any]:
    """Search Semantic Scholar (network opt-in)."""
    text = _text(query, 500)
    if len(text) < 2:
        return {"ok": False, "error": "query must be at least 2 characters"}
    if not allow_network:
        return {"ok": False, "error": "network disabled: pass allow_network=True (user-approved)",
                "hint": "offline ops: normalize_paper, rank_papers, to_csl"}
    cap = max(1, min(int(limit or 10), MAX_LIMIT))
    try:
        result = (client or _client()).search_paper(text, limit=cap)
        raw = list(getattr(result, "items", None) or result or [])
        papers = []
        for item in raw[:cap]:
            try:
                papers.append(normalize_paper(item))
            except Exception:
                continue
        return {"ok": True, "query": text, "count": len(papers), "papers": papers}
    except Exception as exc:
        return {"ok": False, "query": text, "error": f"{type(exc).__name__}: {exc}"}


def info() -> Dict[str, Any]:
    return {
        "number": 8,
        "name": "semanticscholar",
        "repo": REPO,
        "package": PACKAGE,
        "pinned_version": PINNED_VERSION,
        "installed_version": INSTALLED_VERSION,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": AVAILABLE,
        "load_error": LOAD_ERROR,
        "network_policy": "opt-in per call via allow_network=True",
        "env_optional": ["S2_API_KEY"],
        "env_present": {"S2_API_KEY": bool(os.getenv("S2_API_KEY"))},
        "ops": ["normalize_paper", "rank_papers", "to_csl", "get_paper", "search", "info"],
        "native_tools": ["s2_paper", "s2_search", "s2_rank", "s2_info"],
        "limits": {"max_limit": MAX_LIMIT},
    }


def tool_paper(paper_id: str, allow_network: bool = False) -> Dict[str, Any]:
    return get_paper(paper_id, allow_network=allow_network)


def tool_search(query: str, limit: int = 10, allow_network: bool = False) -> Dict[str, Any]:
    return search(query, limit, allow_network=allow_network)


def tool_rank(papers: Any, key: str = "citations", limit: int = 20) -> Dict[str, Any]:
    return rank_papers(papers, key, limit)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "PACKAGE", "PINNED_VERSION", "LICENSE", "AVAILABLE",
           "INSTALLED_VERSION", "normalize_paper", "rank_papers", "to_csl",
           "get_paper", "search", "info", "tool_paper", "tool_search",
           "tool_rank", "tool_info"]
