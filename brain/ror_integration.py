"""ROR API — Research Organization Registry (600-list #240).

Upstream: https://github.com/ror-community/ror-api (MIT, verified via GitHub API
2026-12-20). No code copied; independent parser for the public ROR **v2 JSON
organization records** + filters.

Ops (offline, deterministic)
    parse_organizations(payload)   ROR JSON (items/list) -> compact records
    filter_organizations(orgs, country, type, query)  simple filters
    summarize(orgs)                counts by country/type
    info()
"""

from __future__ import annotations

import json
import re
from typing import Any, Dict, List

REPO = "https://github.com/ror-community/ror-api"
LICENSE = "MIT"
LICENSE_VERIFIED = "GitHub API license.spdx_id == MIT (2026-12-20)"
MAX_ITEMS = 5_000


def _text(value: Any, limit: int = 300) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def _normalize(item: Dict[str, Any]) -> Dict[str, Any]:
    names = item.get("names") if isinstance(item.get("names"), list) else []
    display = ""
    acronyms: List[str] = []
    for name in names:
        if not isinstance(name, dict):
            continue
        if name.get("types") and "ror_display" in (name.get("types") or []):
            display = _text(name.get("value"), 300)
        if "acronym" in (name.get("types") or []):
            acronyms.append(_text(name.get("value"), 80))
    if not display and names and isinstance(names[0], dict):
        display = _text(names[0].get("value"), 300)
    if not display:
        display = _text(item.get("name"), 300)  # ROR v1 shape
    if not acronyms and isinstance(item.get("acronyms"), list):
        acronyms = [_text(a, 80) for a in item["acronyms"]][:5]
    types = item.get("types") if isinstance(item.get("types"), list) else []
    locations = item.get("locations") if isinstance(item.get("locations"), list) else []
    country = ""
    city = ""
    if locations and isinstance(locations[0], dict):
        geonames = locations[0].get("geonames_details") if isinstance(
            locations[0].get("geonames_details"), dict) else {}
        country = _text(geonames.get("country_name") or geonames.get("country_code"), 80)
        city = _text(geonames.get("name"), 80)
    if not country and isinstance(item.get("country"), dict):
        raw_country = item["country"]
        country = _text(raw_country.get("country_name") or raw_country.get("country_code"), 80)
    links = item.get("links") if isinstance(item.get("links"), list) else []
    website = ""
    if links and isinstance(links[0], dict):
        website = _text(links[0].get("value"), 200)
    return {"id": _text(item.get("id"), 120), "name": display,
            "acronyms": acronyms[:5], "types": [_text(t, 40) for t in types][:5],
            "country": country, "city": city, "website": website,
            "established": item.get("established")}


def parse_organizations(payload: Any) -> Dict[str, Any]:
    """Parse a ROR API JSON response (offline)."""
    if isinstance(payload, str):
        try:
            data = json.loads(payload)
        except Exception as exc:
            return {"ok": False, "error": f"invalid JSON: {exc}"}
    else:
        data = payload
    if isinstance(data, dict):
        items = data.get("items") if isinstance(data.get("items"), list) else [data]
    elif isinstance(data, list):
        items = data
    else:
        return {"ok": False, "error": "payload must be an object or list"}
    orgs = [_normalize(item) for item in items[:MAX_ITEMS] if isinstance(item, dict)]
    if not orgs:
        return {"ok": False, "error": "no organization records found"}
    return {"ok": True, "count": len(orgs), "organizations": orgs}


def filter_organizations(orgs: Any, country: str = "", org_type: str = "",
                         query: str = "") -> Dict[str, Any]:
    """Filter normalized ROR organizations (offline)."""
    if not isinstance(orgs, (list, tuple)):
        return {"ok": False, "error": "organizations must be a list"}
    want_country = _text(country, 80).casefold()
    want_type = _text(org_type, 40).casefold()
    want_query = _text(query, 120).casefold()
    hits: List[Dict[str, Any]] = []
    for org in orgs:
        if not isinstance(org, dict):
            continue
        if want_country and _text(org.get("country"), 80).casefold() != want_country:
            continue
        if want_type and want_type not in [t.casefold() for t in org.get("types") or []]:
            continue
        if want_query:
            hay = " ".join([_text(org.get("name"), 300)] +
                           [str(a) for a in org.get("acronyms") or []]).casefold()
            if want_query not in hay:
                continue
        hits.append(org)
    return {"ok": True, "count": len(hits), "organizations": hits[:500]}


def summarize(orgs: Any) -> Dict[str, Any]:
    """Count organizations by country and type (offline)."""
    if not isinstance(orgs, (list, tuple)):
        return {"ok": False, "error": "organizations must be a list"}
    by_country: Dict[str, int] = {}
    by_type: Dict[str, int] = {}
    for org in orgs:
        if not isinstance(org, dict):
            continue
        country = _text(org.get("country"), 80) or "(unknown)"
        by_country[country] = by_country.get(country, 0) + 1
        for kind in org.get("types") or ["(none)"]:
            by_type[str(kind)] = by_type.get(str(kind), 0) + 1

    def top(mapping: Dict[str, int]) -> List[Dict[str, Any]]:
        return [{"value": k, "count": v}
                for k, v in sorted(mapping.items(), key=lambda kv: (-kv[1], kv[0]))[:20]]

    return {"ok": True, "total": len(orgs), "by_country": top(by_country),
            "by_type": top(by_type)}


def info() -> Dict[str, Any]:
    return {
        "number": 240,
        "name": "ROR API",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["parse_organizations", "filter_organizations", "summarize", "info"],
        "native_tools": ["ror_orgs", "ror_filter", "ror_summary", "ror_info"],
        "limits": {"max_items": MAX_ITEMS},
        "note": "independent ROR v2 JSON parser; no code copied",
    }


def tool_orgs(payload: Any) -> Dict[str, Any]:
    return parse_organizations(payload)


def tool_filter(orgs: Any, country: str = "", org_type: str = "",
                query: str = "") -> Dict[str, Any]:
    return filter_organizations(orgs, country, org_type, query)


def tool_summary(orgs: Any) -> Dict[str, Any]:
    return summarize(orgs)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "parse_organizations", "filter_organizations",
           "summarize", "info", "tool_orgs", "tool_filter", "tool_summary", "tool_info"]
