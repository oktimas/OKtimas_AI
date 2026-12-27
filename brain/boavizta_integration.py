"""Boavizta — digital equipment impact estimation (600-list #288).

Upstream: https://github.com/Boavizta/boaviztapi
License: **AGPL-3.0** (verified via GitHub API 2026-12-19). No code is copied;
this module is an independent implementation of the public **impact estimation
methodology** (usage energy × intensity + embodied manufacturing) and the
boaviztapi request payload shapes.

Ops (offline, deterministic)
    estimate_impact(usage_hours, power_w, pue, intensity_g_per_kwh, embodied_kg)
    server_payload(name, cpu_cores, ram_gb, ssd_gb)
    cloud_payload(provider, instance_type, region, usage_hours)
    info()

Note: default embodied factors are **configurable inputs**, not looked-up
databases — pass explicit numbers for authoritative results.
"""

from __future__ import annotations

import re
from typing import Any, Dict

REPO = "https://github.com/Boavizta/boaviztapi"
LICENSE = "AGPL-3.0"
LICENSE_VERIFIED = "GitHub API license.spdx_id == AGPL-3.0 (2026-12-19); no code copied"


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


def estimate_impact(usage_hours: Any, power_w: Any, pue: Any = 1.2,
                    intensity_g_per_kwh: Any = 400.0,
                    embodied_kg: Any = 0.0) -> Dict[str, Any]:
    """Usage + embodied CO2e estimate (offline)."""
    try:
        hours = _num(usage_hours, "usage_hours", 0, 1_000_000)
        watts = _num(power_w, "power_w", 0, 100_000)
        pue_v = _num(pue, "pue", 1.0, 5.0)
        intensity = _num(intensity_g_per_kwh, "intensity_g_per_kwh", 0, 2000)
        embodied = _num(embodied_kg, "embodied_kg", 0, 1_000_000)
    except ValueError as exc:
        return {"ok": False, "error": str(exc)}
    energy_kwh = watts * hours * pue_v / 1000.0
    use_kg = energy_kwh * intensity / 1000.0
    total = use_kg + embodied
    return {"ok": True, "energy_kwh": round(energy_kwh, 6),
            "use_kg_co2e": round(use_kg, 6),
            "embodied_kg_co2e": round(embodied, 6),
            "total_kg_co2e": round(total, 6),
            "pue": pue_v, "intensity_g_per_kwh": intensity,
            "method": "linear: energy = W*h*PUE/1000; total = energy*I/1000 + embodied"}


def server_payload(name: str, cpu_cores: int = 8, ram_gb: int = 32,
                   ssd_gb: int = 512) -> Dict[str, Any]:
    """Build a boaviztapi server configuration payload (offline)."""
    label = _text(name, 120)
    if not label:
        return {"ok": False, "error": "name is required"}
    try:
        cores = int(cpu_cores)
        ram = int(ram_gb)
        ssd = int(ssd_gb)
    except Exception:
        return {"ok": False, "error": "cpu_cores/ram_gb/ssd_gb must be integers"}
    if not (1 <= cores <= 256) or not (0 <= ram <= 4096) or not (0 <= ssd <= 100_000):
        return {"ok": False, "error": "component sizes out of range"}
    payload = {"name": label, "configuration": {
        "cpu": {"units": 1, "core_units": cores},
        "ram": {"capacity": ram},
        "disk": [{"capacity": ssd}],
    }}
    return {"ok": True, "payload": payload, "endpoint": "/v1/server/"}


def cloud_payload(provider: str, instance_type: str, region: str = "",
                  usage_hours: Any = 1.0) -> Dict[str, Any]:
    """Build a boaviztapi cloud-instance payload (offline)."""
    prov = _text(provider, 40)
    kind = _text(instance_type, 80)
    if prov not in ("aws", "azure", "gcp"):
        return {"ok": False, "error": "provider must be aws/azure/gcp"}
    if not kind:
        return {"ok": False, "error": "instance_type is required"}
    try:
        hours = float(usage_hours)
    except Exception:
        return {"ok": False, "error": "usage_hours must be numeric"}
    if hours <= 0 or hours > 1_000_000:
        return {"ok": False, "error": "usage_hours must be > 0"}
    payload = {"provider": prov, "instance_type": kind,
               "usage": {"hours_use_time": hours}}
    if region:
        payload["usage"]["region"] = _text(region, 40)
    return {"ok": True, "payload": payload, "endpoint": "/v1/cloud/instance/"}


def info() -> Dict[str, Any]:
    return {
        "number": 288,
        "name": "Boavizta",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["estimate_impact", "server_payload", "cloud_payload", "info"],
        "native_tools": ["boavizta_estimate", "boavizta_server", "boavizta_cloud", "boavizta_info"],
        "note": "independent impact methodology + API contract; AGPL code not copied",
    }


def tool_estimate(usage_hours: Any, power_w: Any, pue: Any = 1.2,
                  intensity_g_per_kwh: Any = 400.0,
                  embodied_kg: Any = 0.0) -> Dict[str, Any]:
    return estimate_impact(usage_hours, power_w, pue, intensity_g_per_kwh, embodied_kg)


def tool_server(name: str, cpu_cores: int = 8, ram_gb: int = 32,
                ssd_gb: int = 512) -> Dict[str, Any]:
    return server_payload(name, cpu_cores, ram_gb, ssd_gb)


def tool_cloud(provider: str, instance_type: str, region: str = "",
               usage_hours: Any = 1.0) -> Dict[str, Any]:
    return cloud_payload(provider, instance_type, region, usage_hours)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "estimate_impact", "server_payload", "cloud_payload",
           "info", "tool_estimate", "tool_server", "tool_cloud", "tool_info"]
