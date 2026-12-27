"""Green Button / ESPI — energy usage XML (600-list #306).

Upstream: https://github.com/GreenButtonAlliance/OpenESPI-GreenButton-Java
(Apache-2.0, verified via GitHub API 2026-12-18). Independent implementation of
the public **ESPI / Green Button Atom XML** format (IntervalBlock readings).

Ops (offline, deterministic)
    parse_usage(xml_text)   IntervalReading entries -> totals + readings
    info()
"""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from typing import Any, Dict, List

REPO = "https://github.com/GreenButtonAlliance/OpenESPI-GreenButton-Java"
LICENSE = "Apache-2.0"
LICENSE_VERIFIED = "GitHub API license.spdx_id == Apache-2.0 (2026-12-18)"
MAX_TEXT = 50_000_000
MAX_READINGS = 100_000


def _text(value: Any, limit: int = 300) -> str:
    s = "" if value is None else str(value)
    return s.strip()[:limit]


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1] if "}" in tag else tag


def _find_text(node, name: str) -> str:
    for child in node.iter():
        if _local(str(child.tag)) == name:
            return _text(child.text, 400)
    return ""


def parse_usage(payload: str) -> Dict[str, Any]:
    """Parse a Green Button / ESPI XML document (offline)."""
    if not isinstance(payload, str):
        return {"ok": False, "error": "payload must be a string"}
    if len(payload) > MAX_TEXT:
        return {"ok": False, "error": f"payload too large (> {MAX_TEXT} bytes)"}
    try:
        root = ET.fromstring(payload.lstrip("\ufeff"))
    except ET.ParseError as exc:
        return {"ok": False, "error": f"invalid XML: {exc}"}
    readings: List[Dict[str, Any]] = []
    total = 0.0
    for node in root.iter():
        if _local(str(node.tag)) != "IntervalReading":
            continue
        if len(readings) >= MAX_READINGS:
            break
        value_text = _find_text(node, "value")
        try:
            value = float(value_text)
        except Exception:
            value = None
        start = _find_text(node, "start")
        duration = _find_text(node, "duration")
        readings.append({"start": start, "duration": duration, "value": value,
                         "unit": _text(node.get("unit") or "", 20)})
        if value is not None:
            total += value
    if not readings:
        return {"ok": False, "error": "no IntervalReading elements found"}
    values = [r["value"] for r in readings if r["value"] is not None]
    return {"ok": True, "readings": len(readings),
            "total": round(total, 6),
            "min": round(min(values), 6) if values else None,
            "max": round(max(values), 6) if values else None,
            "first_start": readings[0]["start"],
            "sample": readings[:20]}


def info() -> Dict[str, Any]:
    return {
        "number": 306,
        "name": "Green Button / ESPI",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["parse_usage", "info"],
        "native_tools": ["gb_usage", "gb_info"],
        "limits": {"max_readings": MAX_READINGS},
        "note": "independent ESPI XML parser; no Java code copied",
    }


def tool_usage(payload: str) -> Dict[str, Any]:
    return parse_usage(payload)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "parse_usage", "info", "tool_usage", "tool_info"]
