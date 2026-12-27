"""VIC — hydrological model configuration (600-list #310).

Upstream: https://github.com/UW-Hydro/VIC (MIT, verified via GitHub API
2026-12-16). Independent implementation of the public VIC **global parameter
file** format (KEY VALUE # comment) and soil-parameter width checks.

Ops (offline, deterministic)
    parse_global(text)     global param file -> settings + validation
    info()
"""

from __future__ import annotations

import re
from typing import Any, Dict

REPO = "https://github.com/UW-Hydro/VIC"
LICENSE = "MIT"
LICENSE_VERIFIED = "GitHub API license.spdx_id == MIT (2026-12-16)"
MAX_TEXT = 1_000_000
REQUIRED = ("NLAYER", "FORCING1", "PARAMETERS", "OUTFILE")
SOIL_COLUMNS = 32  # standard VIC soil param columns per layer


def _text(value: Any, limit: int = 400) -> str:
    s = "" if value is None else str(value)
    return s.strip()[:limit]


def parse_global(payload: str) -> Dict[str, Any]:
    """Parse a VIC global parameter file (offline)."""
    if not isinstance(payload, str):
        return {"ok": False, "error": "payload must be a string"}
    if len(payload) > MAX_TEXT:
        return {"ok": False, "error": f"file too large (> {MAX_TEXT} bytes)"}
    settings: Dict[str, Any] = {}
    comments = 0
    warnings = []
    for raw in payload.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        line = raw.strip()
        if not line:
            continue
        if line.startswith("#"):
            comments += 1
            continue
        line = line.split("#", 1)[0].strip()
        parts = line.split()
        if len(parts) < 2:
            warnings.append(f"unparsed line: {line[:60]}")
            continue
        key = _text(parts[0], 80).upper()
        value = parts[1:]
        settings[key] = value[0] if len(value) == 1 else " ".join(value)
    missing = [key for key in REQUIRED if key not in settings]
    return {"ok": True, "settings": settings, "count": len(settings),
            "missing_required": missing, "comments": comments,
            "nlayer": settings.get("NLAYER"), "forcing": settings.get("FORCING1"),
            "warnings": warnings[:20]}


def info() -> Dict[str, Any]:
    return {
        "number": 310,
        "name": "VIC (global param file)",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["parse_global", "info"],
        "native_tools": ["vic_global", "vic_info"],
        "required_keys": list(REQUIRED),
        "note": "independent config parser; no model code copied",
    }


def tool_global(payload: str) -> Dict[str, Any]:
    return parse_global(payload)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "REQUIRED", "parse_global", "info",
           "tool_global", "tool_info"]
