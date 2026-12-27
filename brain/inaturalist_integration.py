"""iNaturalist — observations data (repo #254).

Upstream: https://github.com/inaturalist/inaturalist (MIT, verified via GitHub API
2026-12-10). Independent implementation of the public observation JSON contract;
no upstream code is copied.

Ops (offline, deterministic)
    normalize_observation(o)     observation JSON -> compact record
    species_ranking(observations, limit)   top species by count
    date_range(observations)     earliest/latest observation dates
    info()

Safety
    * Fully offline; no account/API key needed.
    * Input caps (5,000 observations); errors -> {"ok": False}.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List

REPO = "https://github.com/inaturalist/inaturalist"
LICENSE = "MIT"
LICENSE_VERIFIED = "GitHub API license.spdx_id == MIT (2026-12-10)"
MAX_ITEMS = 5_000


def _text(value: Any, limit: int = 300) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def _date(value: Any) -> str:
    text = _text(value, 40)
    match = re.match(r"^(\d{4}-\d{2}-\d{2})", text)
    return match.group(1) if match else ""


def normalize_observation(item: Any) -> Dict[str, Any]:
    """Normalize an iNaturalist observation (offline)."""
    if not isinstance(item, dict):
        raise ValueError("observation must be a mapping")
    taxon = item.get("taxon") if isinstance(item.get("taxon"), dict) else {}
    geojson = item.get("geojson") if isinstance(item.get("geojson"), dict) else {}
    coords = geojson.get("coordinates") if isinstance(geojson.get("coordinates"), list) else []
    lon = coords[0] if len(coords) == 2 else None
    lat = coords[1] if len(coords) == 2 else None
    user = item.get("user") if isinstance(item.get("user"), dict) else {}
    return {
        "id": item.get("id"),
        "species": _text(taxon.get("name") or item.get("species_guess"), 200),
        "common_name": _text(taxon.get("preferred_common_name"), 200),
        "observed_on": _date(item.get("observed_on") or item.get("observed_on_string")),
        "quality_grade": _text(item.get("quality_grade"), 40),
        "place": _text(item.get("place_guess"), 200),
        "user": _text(user.get("login"), 120),
        "lat": lat,
        "lon": lon,
    }


def species_ranking(observations: Any, limit: int = 10) -> Dict[str, Any]:
    """Count observations per species, sorted desc (offline)."""
    if not isinstance(observations, (list, tuple)):
        return {"ok": False, "error": "observations must be a list"}
    counts: Dict[str, int] = {}
    total = 0
    for item in list(observations)[:MAX_ITEMS]:
        try:
            rec = normalize_observation(item)
        except Exception:
            continue
        name = rec["species"] or "(unknown)"
        counts[name] = counts.get(name, 0) + 1
        total += 1
    ordered = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    cap = max(1, min(int(limit or 10), 100))
    return {"ok": True, "total": total,
            "species": [{"name": k, "count": v} for k, v in ordered[:cap]],
            "unique_species": len(counts)}


def date_range(observations: Any) -> Dict[str, Any]:
    """Earliest/latest observation dates (offline)."""
    if not isinstance(observations, (list, tuple)):
        return {"ok": False, "error": "observations must be a list"}
    dates: List[str] = []
    for item in list(observations)[:MAX_ITEMS]:
        try:
            day = normalize_observation(item)["observed_on"]
        except Exception:
            continue
        if day:
            dates.append(day)
    if not dates:
        return {"ok": True, "earliest": "", "latest": "", "count": 0,
                "days": 0}
    dates.sort()
    from datetime import date

    try:
        span = (date.fromisoformat(dates[-1]) - date.fromisoformat(dates[0])).days
    except Exception:
        span = 0
    return {"ok": True, "earliest": dates[0], "latest": dates[-1],
            "count": len(dates), "days": span}


def info() -> Dict[str, Any]:
    return {
        "number": 254,
        "name": "iNaturalist",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["normalize_observation", "species_ranking", "date_range", "info"],
        "native_tools": ["inat_normalize", "inat_species", "inat_dates", "inat_info"],
        "limits": {"max_items": MAX_ITEMS},
        "note": "independent observation-contract implementation",
    }


def tool_normalize(item: Any) -> Dict[str, Any]:
    try:
        return {"ok": True, "observation": normalize_observation(item)}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def tool_species(observations: Any, limit: int = 10) -> Dict[str, Any]:
    return species_ranking(observations, limit)


def tool_dates(observations: Any) -> Dict[str, Any]:
    return date_range(observations)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "normalize_observation", "species_ranking",
           "date_range", "info", "tool_normalize", "tool_species", "tool_dates", "tool_info"]
