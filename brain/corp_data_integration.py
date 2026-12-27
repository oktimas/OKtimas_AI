"""Open corporate / government data APIs for OKTIMAS — rows #605, #608, #609, #613, #614.

Clean-room native REST clients (httpx):

| Row | Source | Base URL | Auth |
|---|---|---|---|
| 605 | OpenCorporates | https://api.opencorporates.com/v0.4 | optional ``api_token`` |
| 608 | GLEIF (LEI) | https://api.gleif.org/api/v1 | none (public) |
| 609 | Companies House (UK) | https://api.company-information.service.gov.uk | Basic (API key : "") |
| 613 | World Bank data | https://api.worldbank.org/v2 | none (public) |
| 614 | Grants.gov | https://api.grants.gov/v1 | none (public POST) |

Read-only GET/POST search calls. Keys only from env:
``OPENCORPORATES_API_TOKEN``, ``COMPANIES_HOUSE_API_KEY``.
"""

from __future__ import annotations

import json
import logging
import os
from typing import Any, Mapping
from urllib.parse import quote, urlencode

_logger = logging.getLogger("oktimas.corp_data")

_BASES = {
    "opencorporates": "https://api.opencorporates.com/v0.4",
    "gleif": "https://api.gleif.org/api/v1",
    "companieshouse": "https://api.companieshouse.gov.uk" if False else "https://api.company-information.service.gov.uk",
    "worldbank": "https://api.worldbank.org/v2",
    "grantsgov": "https://api.grants.gov/v1",
}
_REPOS = {
    "opencorporates": "https://github.com/opencorporates",
    "gleif": "https://github.com/gleif",
    "companieshouse": "https://github.com/companyhouse",
    "worldbank": "https://github.com/worldbank",
    "grantsgov": "https://www.grants.gov",
}


def _httpx() -> Any | None:
    try:
        import httpx  # type: ignore
        return httpx
    except Exception:  # pragma: no cover
        return None


def is_corp_data_available() -> bool:
    return _httpx() is not None


def corp_build_request(source: str, path: str = "", *, params: Mapping[str, Any] | None = None,
                       body: Any = None, method: str = "GET") -> dict[str, Any]:
    """Build URL/headers/body for a corporate-data API call (pure, offline)."""
    name = str(source or "").strip().lower()
    base = _BASES.get(name)
    if not base:
        return {"ok": False, "error": f"unknown source {source!r}; valid: {sorted(_BASES)}"}
    p = str(path or "").strip()
    url = base + (p if not p or p.startswith("/") else "/" + p)
    query = {k: v for k, v in dict(params or {}).items() if v not in (None, "")}
    if name == "opencorporates":
        token = (os.getenv("OPENCORPORATES_API_TOKEN") or "").strip()
        if token and "api_token" not in query:
            query["api_token"] = token
    if query:
        url += ("&" if "?" in url else "?") + urlencode(query)
    headers: dict[str, str] = {"Accept": "application/json", "User-Agent": "OKTIMAS/1.0 (corp-data)"}
    auth = None
    if name == "companieshouse":
        key = (os.getenv("COMPANIES_HOUSE_API_KEY") or "").strip()
        if not key:
            return {"ok": False, "error": "missing credentials: set COMPANIES_HOUSE_API_KEY"}
        auth = {"username": key, "password": ""}
    payload = None
    if body is not None:
        headers["Content-Type"] = "application/json"
        payload = body if isinstance(body, str) else json.dumps(body, separators=(",", ":"))
    return {"ok": True, "source": name, "method": str(method or "GET").upper(), "url": url,
            "headers": headers, "auth": auth, "body": payload}


def _call(source: str, path: str = "", *, params: Mapping[str, Any] | None = None,
          body: Any = None, method: str = "GET") -> dict[str, Any]:
    httpx = _httpx()
    if httpx is None:
        return {"ok": False, "error": "httpx not installed"}
    built = corp_build_request(source, path, params=params, body=body, method=method)
    if not built.get("ok"):
        return built
    auth = built.get("auth")
    try:
        with httpx.Client(timeout=30.0, follow_redirects=True) as client:
            response = client.request(built["method"], built["url"], headers=built["headers"],
                                      auth=(auth["username"], auth["password"]) if auth else None,
                                      content=built["body"].encode("utf-8") if built["body"] else None)
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    try:
        data: Any = response.json()
    except Exception:
        data = {"raw": response.text[:2000]}
    out: dict[str, Any] = {"ok": response.is_success, "status": response.status_code,
                           "source": built["source"], "data": data}
    if not response.is_success:
        out["error"] = f"HTTP {response.status_code}"
    return out


# --------------------------------------------------------------------------- #
# OpenCorporates (#605)
# --------------------------------------------------------------------------- #
def opencorporates_search_companies(query: str, per_page: int = 10) -> dict[str, Any]:
    query = str(query or "").strip()
    if not query:
        return {"ok": False, "error": "query is required"}
    return _call("opencorporates", "/companies/search",
                 params={"q": query, "per_page": int(per_page or 10)})


def opencorporates_get_company(jurisdiction: str, company_number: str) -> dict[str, Any]:
    jurisdiction = str(jurisdiction or "").strip().lower()
    company_number = str(company_number or "").strip()
    if not jurisdiction or not company_number:
        return {"ok": False, "error": "jurisdiction and company_number are required"}
    return _call("opencorporates", f"/companies/{quote(jurisdiction)}/{quote(company_number)}")


# --------------------------------------------------------------------------- #
# GLEIF (#608)
# --------------------------------------------------------------------------- #
def gleif_search_lei(query: str, page_size: int = 10) -> dict[str, Any]:
    query = str(query or "").strip()
    if not query:
        return {"ok": False, "error": "query is required"}
    return _call("gleif", "/lei-records",
                 params={"filter[fulltext]": query, "page[size]": int(page_size or 10)})


def gleif_get_lei(lei: str) -> dict[str, Any]:
    lei = str(lei or "").strip()
    if not lei:
        return {"ok": False, "error": "lei is required"}
    return _call("gleif", "/lei-records/" + quote(lei, safe=""))


# --------------------------------------------------------------------------- #
# Companies House (#609)
# --------------------------------------------------------------------------- #
def companieshouse_search(query: str, items_per_page: int = 10) -> dict[str, Any]:
    query = str(query or "").strip()
    if not query:
        return {"ok": False, "error": "query is required"}
    return _call("companieshouse", "/search/companies",
                 params={"q": query, "items_per_page": int(items_per_page or 10)})


def companieshouse_get_company(company_number: str) -> dict[str, Any]:
    company_number = str(company_number or "").strip()
    if not company_number:
        return {"ok": False, "error": "company_number is required"}
    return _call("companieshouse", "/company/" + quote(company_number, safe=""))


def companieshouse_get_officers(company_number: str) -> dict[str, Any]:
    company_number = str(company_number or "").strip()
    if not company_number:
        return {"ok": False, "error": "company_number is required"}
    return _call("companieshouse", f"/company/{quote(company_number, safe='')}/officers")


# --------------------------------------------------------------------------- #
# World Bank data (#613) — public data API (procurement row: worldbank org)
# --------------------------------------------------------------------------- #
def worldbank_indicator(country: str, indicator: str = "NY.GDP.MKTP.CD",
                        per_page: int = 10) -> dict[str, Any]:
    country = str(country or "").strip()
    indicator = str(indicator or "").strip()
    if not country or not indicator:
        return {"ok": False, "error": "country and indicator are required"}
    return _call("worldbank", f"/country/{quote(country)}/indicator/{quote(indicator)}",
                 params={"format": "json", "per_page": int(per_page or 10)})


def worldbank_countries() -> dict[str, Any]:
    return _call("worldbank", "/country", params={"format": "json"})


# --------------------------------------------------------------------------- #
# Grants.gov (#614)
# --------------------------------------------------------------------------- #
def grantsgov_search(keyword: str, rows: int = 10,
                     opp_statuses: str = "forecasted|posted") -> dict[str, Any]:
    keyword = str(keyword or "").strip()
    if not keyword:
        return {"ok": False, "error": "keyword is required"}
    return _call("grantsgov", "/search2", method="POST",
                 body={"keyword": keyword, "rows": int(rows or 10),
                       "oppStatuses": str(opp_statuses or "forecasted|posted")})


def corp_data_get_info() -> dict[str, Any]:
    return {
        "name": "Open corporate / government data APIs",
        "sources": dict(_BASES),
        "repos": dict(_REPOS),
        "license": "clean-room native clients (public REST APIs)",
        "available": is_corp_data_available(),
        "env_optional": ["OPENCORPORATES_API_TOKEN", "COMPANIES_HOUSE_API_KEY"],
        "capabilities": [
            "is_corp_data_available",
            "corp_build_request",
            "opencorporates_search_companies", "opencorporates_get_company",
            "gleif_search_lei", "gleif_get_lei",
            "companieshouse_search", "companieshouse_get_company",
            "companieshouse_get_officers",
            "worldbank_indicator", "worldbank_countries",
            "grantsgov_search",
        ],
    }


__all__ = [
    "is_corp_data_available",
    "corp_build_request",
    "opencorporates_search_companies",
    "opencorporates_get_company",
    "gleif_search_lei",
    "gleif_get_lei",
    "companieshouse_search",
    "companieshouse_get_company",
    "companieshouse_get_officers",
    "worldbank_indicator",
    "worldbank_countries",
    "grantsgov_search",
    "corp_data_get_info",
]
