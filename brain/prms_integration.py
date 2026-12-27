"""PRMS — parameter/control files (600-list #311).

Upstream: https://github.com/nhm-usgs/prms
License: **NO LICENSE DECLARED** (GitHub API `license: null`, 2026-12-16; USGS
software). No Fortran code is copied; this module independently parses the public
PRMS **parameter file** format (`**dim` lines, `key value` pairs).

Ops (offline, deterministic)
    parse_parameters(text)   params + dimensions + comments
    info()
"""

from __future__ import annotations

import re
from typing import Any, Dict, List

REPO = "https://github.com/nhm-usgs/prms"
LICENSE = "none declared (GitHub license: null)"
LICENSE_VERIFIED = "GitHub API license: null (2026-12-16); independent format parser"
MAX_TEXT = 5_000_000


def _text(value: Any, limit: int = 400) -> str:
    s = "" if value is None else str(value)
    return s.strip()[:limit]


def _smart(value: str):
    v = value.strip()
    if not v:
        return ""
    try:
        if "." in v or "e" in v.lower():
            return float(v)
        return int(v)
    except Exception:
        return v


def parse_parameters(payload: str) -> Dict[str, Any]:
    """Parse a PRMS parameter file (offline)."""
    if not isinstance(payload, str):
        return {"ok": False, "error": "payload must be a string"}
    if len(payload) > MAX_TEXT:
        return {"ok": False, "error": f"file too large (> {MAX_TEXT} bytes)"}
    params: Dict[str, Any] = {}
    dims: Dict[str, int] = {}
    comments = 0
    warnings: List[str] = []
    in_dim_section = False
    for raw in payload.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        line = raw.strip()
        if not line:
            continue
        if line.startswith("**"):
            comments += 1
            body = line[2:].strip().lower()
            if body:
                in_dim_section = "dimension" in body
            continue
        if line.startswith("#"):
            comments += 1
            continue
        parts = line.split()
        if len(parts) < 2:
            warnings.append(f"unparsed line: {line[:60]}")
            continue
        key = _text(parts[0], 80)
        values = [_smart(p) for p in parts[1:]]
        params[key] = values[0] if len(values) == 1 else values
        if in_dim_section and len(values) == 1 and isinstance(values[0], int):
            dims[key] = values[0]
    return {"ok": True, "parameters": params, "count": len(params),
            "dimensions": dims, "comments": comments,
            "warnings": warnings[:20]}


def info() -> Dict[str, Any]:
    return {
        "number": 311,
        "name": "PRMS (parameter files)",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["parse_parameters", "info"],
        "native_tools": ["prms_params", "prms_info"],
        "note": "independent parameter-file parser; no Fortran code copied",
    }


def tool_params(payload: str) -> Dict[str, Any]:
    return parse_parameters(payload)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "parse_parameters", "info",
           "tool_params", "tool_info"]
