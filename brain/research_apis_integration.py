"""Research metadata APIs for OKTIMAS — rows #573–#578.

Clean-room native REST clients (httpx) for public scholarly metadata services:

| Row | API | Base URL | Auth |
|---|---|---|---|
| 573 | OpenAlex | https://api.openalex.org | none (polite: mailto param) |
| 574 | Crossref | https://api.crossref.org | none (polite: mailto param) |
| 575 | DataCite | https://api.datacite.org | none |
| 576 | ORCID | https://pub.orcid.org/v3.0 | none (public API; optional token) |
| 577 | Unpaywall | https://api.unpaywall.org/v2 | email query param required |
| 578 | CORE | https://api.core.ac.uk/v3 | Bearer API key required |

All are read-only GET calls. Keys/email only from env:
``CORE_API_KEY``, ``UNPAYWALL_EMAIL``, ``RESEARCH_MAILTO`` (polite pool),
``ORCID_ACCESS_TOKEN`` (optional).
"""

from __future__ import annotations

import logging
import os
from typing import Any, Mapping
from urllib.parse import quote, urlencode

_logger = logging.getLogger("oktimas.research_apis")

_BASES = {
    "openalex": "https://api.openalex.org",
    "crossref": "https://api.crossref.org",
    "datacite": "https://api.datacite.org",
    "orcid": "https://pub.orcid.org/v3.0",
    "unpaywall": "https://api.unpaywall.org/v2",
    "core": "https://api.core.ac.uk/v3",
}
_REPOS = {
    "openalex": "https://github.com/ourresearch/openalex",
    "crossref": "https://github.com/Crossref/rest-api-doc",
    "datacite": "https://github.com/datacite",
    "orcid": "https://github.com/ORCID",
    "unpaywall": "https://github.com/ourresearch/unpaywall",
    "core": "https://github.com/CORE-API",
}


def _httpx() -> Any | None:
    try:
        import httpx  # type: ignore
        return httpx
    except Exception:  # pragma: no cover
        return None


def is_research_apis_available() -> bool:
    return _httpx() is not None


def research_build_request(api: str, path: str = "", *, params: Mapping[str, Any] | None = None,
                           headers: Mapping[str, str] | None = None) -> dict[str, Any]:
    """Build URL + headers for a research API call (pure, offline)."""
    name = str(api or "").strip().lower()
    base = _BASES.get(name)
    if not base:
        return {"ok": False, "error": f"unknown api {api!r}; valid: {sorted(_BASES)}"}
    p = str(path or "").strip()
    url = base + (p if not p or p.startswith("/") else "/" + p)
    query: dict[str, Any] = {k: v for k, v in dict(params or {}).items() if v not in (None, "")}
    mailto = (os.getenv("RESEARCH_MAILTO") or "").strip()
    if mailto and name in ("openalex", "crossref", "datacite") and "mailto" not in query:
        query["mailto"] = mailto
    if name == "unpaywall":
        email = (os.getenv("UNPAYWALL_EMAIL") or "").strip()
        if email and "email" not in query:
            query["email"] = email
    if query:
        url += ("&" if "?" in url else "?") + urlencode(query)
    hdrs: dict[str, str] = {"Accept": "application/json",
                            "User-Agent": "OKTIMAS/1.0 (research-apis)"}
    if name == "orcid":
        hdrs["Accept"] = "application/json"
        token = (os.getenv("ORCID_ACCESS_TOKEN") or "").strip()
        if token:
            hdrs["Authorization"] = f"Bearer {token}"
    if name == "core":
        key = (os.getenv("CORE_API_KEY") or "").strip()
        if key:
            hdrs["Authorization"] = f"Bearer {key}"
    if headers:
        hdrs.update({str(k): str(v) for k, v in headers.items()})
    return {"ok": True, "api": name, "url": url, "headers": hdrs}


def _request(api: str, path: str = "", *, params: Mapping[str, Any] | None = None,
             require_key: str = "") -> dict[str, Any]:
    httpx = _httpx()
    if httpx is None:
        return {"ok": False, "error": "httpx not installed"}
    if require_key == "CORE_API_KEY" and not (os.getenv("CORE_API_KEY") or "").strip():
        return {"ok": False, "error": "missing credentials: set CORE_API_KEY"}
    if require_key == "UNPAYWALL_EMAIL" and not (os.getenv("UNPAYWALL_EMAIL") or "").strip():
        return {"ok": False, "error": "missing credentials: set UNPAYWALL_EMAIL"}
    built = research_build_request(api, path, params=params)
    if not built.get("ok"):
        return built
    try:
        with httpx.Client(timeout=30.0, follow_redirects=True) as client:
            response = client.get(built["url"], headers=built["headers"])
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    try:
        data: Any = response.json()
    except Exception:
        data = {"raw": response.text[:2000]}
    out: dict[str, Any] = {"ok": response.is_success, "status": response.status_code,
                           "api": built["api"], "data": data}
    if not response.is_success:
        out["error"] = f"HTTP {response.status_code}"
    return out


# --------------------------------------------------------------------------- #
# OpenAlex (#573)
# --------------------------------------------------------------------------- #
def openalex_search_works(query: str, per_page: int = 5) -> dict[str, Any]:
    query = str(query or "").strip()
    if not query:
        return {"ok": False, "error": "query is required"}
    return _request("openalex", "/works", params={"search": query, "per-page": int(per_page or 5)})


def openalex_get_work(doi_or_id: str) -> dict[str, Any]:
    key = str(doi_or_id or "").strip()
    if not key:
        return {"ok": False, "error": "doi_or_id is required"}
    return _request("openalex", "/works/" + quote(key, safe=":/"))


def openalex_search_authors(query: str, per_page: int = 5) -> dict[str, Any]:
    query = str(query or "").strip()
    if not query:
        return {"ok": False, "error": "query is required"}
    return _request("openalex", "/authors", params={"search": query, "per-page": int(per_page or 5)})


# --------------------------------------------------------------------------- #
# Crossref (#574)
# --------------------------------------------------------------------------- #
def crossref_search_works(query: str, rows: int = 5) -> dict[str, Any]:
    query = str(query or "").strip()
    if not query:
        return {"ok": False, "error": "query is required"}
    return _request("crossref", "/works", params={"query": query, "rows": int(rows or 5)})


def crossref_get_work(doi: str) -> dict[str, Any]:
    doi = str(doi or "").strip()
    if not doi:
        return {"ok": False, "error": "doi is required"}
    return _request("crossref", "/works/" + quote(doi, safe="/"))


# --------------------------------------------------------------------------- #
# DataCite (#575)
# --------------------------------------------------------------------------- #
def datacite_search_dois(query: str, page_size: int = 5) -> dict[str, Any]:
    query = str(query or "").strip()
    if not query:
        return {"ok": False, "error": "query is required"}
    return _request("datacite", "/dois", params={"query": query, "page[size]": int(page_size or 5)})


def datacite_get_doi(doi: str) -> dict[str, Any]:
    doi = str(doi or "").strip()
    if not doi:
        return {"ok": False, "error": "doi is required"}
    return _request("datacite", "/dois/" + quote(doi, safe="/"))


# --------------------------------------------------------------------------- #
# ORCID (#576)
# --------------------------------------------------------------------------- #
def orcid_get_works(orcid: str) -> dict[str, Any]:
    orcid = str(orcid or "").strip()
    if not orcid:
        return {"ok": False, "error": "orcid is required"}
    return _request("orcid", f"/{quote(orcid, safe='')}/works")


def orcid_search(query: str, rows: int = 5) -> dict[str, Any]:
    query = str(query or "").strip()
    if not query:
        return {"ok": False, "error": "query is required"}
    return _request("orcid", "/expanded-search/", params={"q": query, "rows": int(rows or 5)})


# --------------------------------------------------------------------------- #
# Unpaywall (#577)
# --------------------------------------------------------------------------- #
def unpaywall_get_doi(doi: str) -> dict[str, Any]:
    doi = str(doi or "").strip()
    if not doi:
        return {"ok": False, "error": "doi is required"}
    return _request("unpaywall", "/" + quote(doi, safe="/"), require_key="UNPAYWALL_EMAIL")


# --------------------------------------------------------------------------- #
# CORE (#578)
# --------------------------------------------------------------------------- #
def core_search_works(query: str, limit: int = 5) -> dict[str, Any]:
    query = str(query or "").strip()
    if not query:
        return {"ok": False, "error": "query is required"}
    return _request("core", "/search/works", params={"q": query, "limit": int(limit or 5)},
                    require_key="CORE_API_KEY")


def research_apis_get_info() -> dict[str, Any]:
    return {
        "name": "Scholarly research APIs (OpenAlex, Crossref, DataCite, ORCID, Unpaywall, CORE)",
        "apis": dict(_BASES),
        "repos": dict(_REPOS),
        "license": "clean-room native clients (public REST APIs)",
        "available": is_research_apis_available(),
        "env_optional": ["RESEARCH_MAILTO", "UNPAYWALL_EMAIL", "CORE_API_KEY", "ORCID_ACCESS_TOKEN"],
        "capabilities": [
            "is_research_apis_available",
            "research_build_request",
            "openalex_search_works", "openalex_get_work", "openalex_search_authors",
            "crossref_search_works", "crossref_get_work",
            "datacite_search_dois", "datacite_get_doi",
            "orcid_get_works", "orcid_search",
            "unpaywall_get_doi",
            "core_search_works",
        ],
    }


__all__ = [
    "is_research_apis_available",
    "research_build_request",
    "openalex_search_works", "openalex_get_work", "openalex_search_authors",
    "crossref_search_works", "crossref_get_work",
    "datacite_search_dois", "datacite_get_doi",
    "orcid_get_works", "orcid_search",
    "unpaywall_get_doi",
    "core_search_works",
    "research_apis_get_info",
]
