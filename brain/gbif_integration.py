"""GBIF — biodiversity occurrence contract (repo #257).

Upstream: https://github.com/gbif/gbif-api (Apache-2.0, verified via GitHub API
2026-12-10). Independent implementation of the public GBIF occurrence search
contract; no upstream code is copied.

Ops (offline, deterministic)
    search_url(base, params)       occurrence search URL builder
    normalize_occurrence(o)        occurrence record -> compact record
    counts(occurrences, field)     count by country/species/basisOfRecord
    info()

Safety
    * Fully offline; no account/API key needed.
    * Input caps (5,000 occurrences); errors -> {"ok": False}.
"""

from __future__ import annotations

import re
from typing import Any, Dict
from urllib.parse import urlencode

REPO = "https://github.com/gbif/gbif-api"
LICENSE = "Apache-2.0"
LICENSE_VERIFIED = "GitHub API license.spdx_id == Apache-2.0 (2026-12-10)"
MAX_ITEMS = 5_000


def _text(value: Any, limit: int = 300) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def search_url(base: str = "https://api.gbif.org", path: str = "/v1/occurrence/search",
               params: Dict[str, Any] = None) -> Dict[str, Any]:
    """Build a GBIF occurrence search URL (offline)."""
    root = _text(base, 300).rstrip("/")
    if not root.startswith("https://"):
        return {"ok": False, "error": "base must be https"}
    route = _text(path, 300)
    if not route.startswith("/v1/"):
        return {"ok": False, "error": "path must start with /v1/"}
    query = {str(k): _text(v, 200) for k, v in (params or {}).items() if v is not None}
    url = root + route + (("?" + urlencode(query)) if query else "")
    return {"ok": True, "url": url, "params": sorted(query)}


def normalize_occurrence(item: Any) -> Dict[str, Any]:
    """Normalize a GBIF occurrence record (offline)."""
    if not isinstance(item, dict):
        raise ValueError("occurrence must be a mapping")
    year = item.get("year")
    try:
        year_i = int(year) if year is not None else 0
    except Exception:
        year_i = 0
    return {
        "key": item.get("key"),
        "scientific_name": _text(item.get("scientificName"), 300),
        "country": _text(item.get("country") or item.get("countryCode"), 80),
        "year": year_i,
        "basis": _text(item.get("basisOfRecord"), 60),
        "lat": item.get("decimalLatitude"),
        "lon": item.get("decimalLongitude"),
        "dataset": _text(item.get("datasetKey"), 80),
        "recorded_by": _text(item.get("recordedBy"), 120),
    }


def counts(occurrences: Any, field: str = "country", limit: int = 10) -> Dict[str, Any]:
    """Count occurrences by a normalized field (offline)."""
    if not isinstance(occurrences, (list, tuple)):
        return {"ok": False, "error": "occurrences must be a list"}
    allowed = {"country", "scientific_name", "basis", "year", "dataset"}
    key = _text(field, 40)
    if key not in allowed:
        return {"ok": False, "error": f"field must be one of {sorted(allowed)}"}
    tally: Dict[str, int] = {}
    for item in list(occurrences)[:MAX_ITEMS]:
        try:
            rec = normalize_occurrence(item)
        except Exception:
            continue
        value = rec.get(key)
        name = str(value) if value not in (None, "") else "(unknown)"
        tally[name] = tally.get(name, 0) + 1
    ordered = sorted(tally.items(), key=lambda kv: (-kv[1], kv[0]))
    cap = max(1, min(int(limit or 10), 100))
    return {"ok": True, "field": key,
            "values": [{"value": k, "count": v} for k, v in ordered[:cap]],
            "distinct": len(tally)}


def info() -> Dict[str, Any]:
    return {
        "number": 257,
        "name": "GBIF API",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["search_url", "normalize_occurrence", "counts", "info"],
        "native_tools": ["gbif_url", "gbif_record", "gbif_counts", "gbif_info"],
        "limits": {"max_items": MAX_ITEMS},
        "note": "independent occurrence-contract implementation",
    }


def tool_url(base: str = "https://api.gbif.org",
             path: str = "/v1/occurrence/search", params: Any = None) -> Dict[str, Any]:
    if params is not None and not isinstance(params, dict):
        return {"ok": False, "error": "params must be a mapping"}
    return search_url(base, path, params)


def tool_record(item: Any) -> Dict[str, Any]:
    try:
        return {"ok": True, "occurrence": normalize_occurrence(item)}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def tool_counts(occurrences: Any, field: str = "country", limit: int = 10) -> Dict[str, Any]:
    return counts(occurrences, field, limit)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "search_url", "normalize_occurrence", "counts",
           "info", "tool_url", "tool_record", "tool_counts", "tool_info"]
