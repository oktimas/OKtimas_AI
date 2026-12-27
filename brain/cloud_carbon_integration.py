"""Cloud Carbon Footprint — cloud energy/emissions estimator (600-list #281).

Upstream: https://github.com/cloud-carbon-footprint/cloud-carbon-footprint
License: **Apache-2.0** (verified via GitHub API 2026-12-10). No upstream code is
copied; this module independently implements the public linear energy/emissions
methodology (watts x hours x PUE / 1000 -> kWh; kWh x intensity -> kgCO2e).

Ops (offline, deterministic)
    estimate(instance_hours, min_watts, max_watts, utilization, pue, intensity)
    summarize(records)      totals by service / region
    info()
"""

from __future__ import annotations

import re
from typing import Any, Dict, List

REPO = "https://github.com/cloud-carbon-footprint/cloud-carbon-footprint"
LICENSE = "Apache-2.0"
LICENSE_VERIFIED = "GitHub API license.spdx_id == Apache-2.0 (2026-12-10)"
MAX_RECORDS = 10_000


def _text(value: Any, limit: int = 200) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def _num(value: Any, name: str, low: float, high: float) -> float:
    try:
        v = float(value)
    except Exception as exc:
        raise ValueError(f"{name} must be a number") from exc
    if not low <= v <= high:
        raise ValueError(f"{name} must be within {low}..{high}")
    return v


def estimate(instance_hours: Any, min_watts: Any = 1.0, max_watts: Any = 100.0,
             utilization: Any = 0.5, pue: Any = 1.1,
             intensity_g_per_kwh: Any = 500.0) -> Dict[str, Any]:
    """Estimate energy (kWh) and emissions (kgCO2e) for cloud usage (offline)."""
    try:
        hours = _num(instance_hours, "instance_hours", 0, 1_000_000)
        low = _num(min_watts, "min_watts", 0.1, 10_000)
        high = _num(max_watts, "max_watts", 0.1, 10_000)
        util = _num(utilization, "utilization", 0.0, 1.0)
        p = _num(pue, "pue", 1.0, 5.0)
        intensity = _num(intensity_g_per_kwh, "intensity_g_per_kwh", 0, 2000)
    except ValueError as exc:
        return {"ok": False, "error": str(exc)}
    if high < low:
        return {"ok": False, "error": "max_watts must be >= min_watts"}
    avg_watts = low + (high - low) * util
    energy_kwh = avg_watts * hours * p / 1000.0
    emissions_kg = energy_kwh * intensity / 1000.0
    return {"ok": True, "avg_watts": round(avg_watts, 3),
            "energy_kwh": round(energy_kwh, 6),
            "emissions_kg": round(emissions_kg, 6),
            "instance_hours": hours, "pue": p,
            "intensity_g_per_kwh": intensity}


def summarize(records: Any) -> Dict[str, Any]:
    """Totals by service/region from estimate records (offline)."""
    if not isinstance(records, (list, tuple)):
        return {"ok": False, "error": "records must be a list"}
    total_kwh = total_kg = total_hours = 0.0
    by_service: Dict[str, float] = {}
    by_region: Dict[str, float] = {}
    counted = 0
    for item in list(records)[:MAX_RECORDS]:
        if not isinstance(item, dict):
            continue
        out = estimate(item.get("instance_hours", 0), item.get("min_watts", 1.0),
                       item.get("max_watts", 100.0), item.get("utilization", 0.5),
                       item.get("pue", 1.1), item.get("intensity_g_per_kwh", 500.0))
        if not out.get("ok"):
            continue
        counted += 1
        total_kwh += out["energy_kwh"]
        total_kg += out["emissions_kg"]
        total_hours += out["instance_hours"]
        service = _text(item.get("service"), 120) or "(unknown)"
        by_service[service] = by_service.get(service, 0.0) + out["emissions_kg"]
        region = _text(item.get("region"), 120) or "(unknown)"
        by_region[region] = by_region.get(region, 0.0) + out["emissions_kg"]

    def top(mapping: Dict[str, float], limit: int = 20) -> List[Dict[str, Any]]:
        return [{"value": k, "emissions_kg": round(v, 6)}
                for k, v in sorted(mapping.items(), key=lambda kv: (-kv[1], kv[0]))[:limit]]

    return {"ok": True, "records": counted, "instance_hours": round(total_hours, 3),
            "total_energy_kwh": round(total_kwh, 6),
            "total_emissions_kg": round(total_kg, 6),
            "emissions_tonnes": round(total_kg / 1000.0, 6),
            "by_service": top(by_service), "by_region": top(by_region)}


def info() -> Dict[str, Any]:
    return {
        "number": 281,
        "name": "Cloud Carbon Footprint",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["estimate", "summarize", "info"],
        "native_tools": ["ccf_estimate", "ccf_summary", "ccf_info"],
        "limits": {"max_records": MAX_RECORDS},
        "note": "independent linear energy/emissions methodology; no code copied",
    }


def tool_estimate(instance_hours: Any, min_watts: Any = 1.0, max_watts: Any = 100.0,
                  utilization: Any = 0.5, pue: Any = 1.1,
                  intensity_g_per_kwh: Any = 500.0) -> Dict[str, Any]:
    return estimate(instance_hours, min_watts, max_watts, utilization, pue,
                    intensity_g_per_kwh)


def tool_summary(records: Any) -> Dict[str, Any]:
    return summarize(records)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "estimate", "summarize", "info",
           "tool_estimate", "tool_summary", "tool_info"]
