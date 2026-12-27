"""SFINCS — coastal flood model input files (600-list #319).

Upstream: https://github.com/Deltares/SFINCS (GPL-3.0, verified via GitHub API
2026-12-16). No Fortran source is copied; this module independently parses the
public SFINCS **input file** format (``key = value`` lines, ``[section]`` groups,
comments).

Ops (offline, deterministic)
    parse_input(text)      .sfincs input -> parameters + sections + warnings
    info()
"""

from __future__ import annotations

import re
from typing import Any, Dict, List

REPO = "https://github.com/Deltares/SFINCS"
LICENSE = "GPL-3.0"
LICENSE_VERIFIED = "GitHub API license.spdx_id == GPL-3.0 (2026-12-16); independent parser"
MAX_TEXT = 2_000_000
REQUIRED_KEYS = ("mmax", "dn", "cdn")


def _text(value: Any, limit: int = 500) -> str:
    s = "" if value is None else str(value)
    return s.strip()[:limit]


def _num(value: str):
    try:
        return float(value)
    except Exception:
        return None


def parse_input(payload: str) -> Dict[str, Any]:
    """Parse SFINCS input text (offline)."""
    if not isinstance(payload, str):
        return {"ok": False, "error": "payload must be a string"}
    if len(payload) > MAX_TEXT:
        return {"ok": False, "error": f"input too large (> {MAX_TEXT} bytes)"}
    params: Dict[str, Any] = {}
    sections: Dict[str, List[str]] = {}
    warnings: List[str] = []
    section = "general"
    for raw in payload.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        line = raw.strip()
        if not line or line.startswith("!") or line.startswith("#"):
            continue
        header = re.match(r"^\[(\w+)\]$", line)
        if header:
            section = header.group(1).lower()
            sections.setdefault(section, [])
            continue
        if "=" in line:
            key, _, value = line.partition("=")
            key = _text(key, 60).lower()
            value = _text(value, 400)
            if not key:
                warnings.append(f"empty key: {line[:60]}")
                continue
            params[key] = _num(value) if _num(value) is not None else value
            if section != "general":
                sections.setdefault(section, []).append(key)
        else:
            warnings.append(f"unparsed line: {line[:60]}")
    missing = [key for key in REQUIRED_KEYS if key not in params]
    return {"ok": True, "parameters": params, "count": len(params),
            "sections": {k: sorted(set(v)) for k, v in sections.items()},
            "missing_required": missing,
            "warnings": warnings[:20],
            "grid": {
                "x0": params.get("x0"), "y0": params.get("y0"),
                "mmax": params.get("mmax"), "nmax": params.get("nmax"),
                "dx": params.get("dx"), "dy": params.get("dy"),
            }}


def info() -> Dict[str, Any]:
    return {
        "number": 319,
        "name": "SFINCS (input files)",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["parse_input", "info"],
        "native_tools": ["sfincs_input", "sfincs_info"],
        "required_keys": list(REQUIRED_KEYS),
        "note": "independent input-file parser; no Fortran code copied",
    }


def tool_input(payload: str) -> Dict[str, Any]:
    return parse_input(payload)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "REQUIRED_KEYS", "parse_input", "info",
           "tool_input", "tool_info"]
