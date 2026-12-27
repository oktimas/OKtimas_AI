"""SUMMA — model configuration files (600-list #309).

Upstream: https://github.com/CH-Earth/summa (list slug NCAR/summa now redirects
here). **GPL-3.0** verified via GitHub API 2026-12-16. No Fortran code is copied;
this module independently parses the public SUMMA **fileManager.txt** settings file.

Ops (offline, deterministic)
    parse_filemanager(text)   key=value config -> settings + validation
    info()
"""

from __future__ import annotations

import re
from typing import Any, Dict

REPO = "https://github.com/CH-Earth/summa"
LIST_URL = "https://github.com/NCAR/summa (redirects to CH-Earth/summa)"
LICENSE = "GPL-3.0"
LICENSE_VERIFIED = "GitHub API license.spdx_id == GPL-3.0 (2026-12-16); independent parser"
MAX_TEXT = 1_000_000
REQUIRED_KEYS = ("settingsPath", "forcingPath", "parameterPath", "outputPath")


def _text(value: Any, limit: int = 500) -> str:
    s = "" if value is None else str(value)
    return s.strip()[:limit]


def parse_filemanager(payload: str) -> Dict[str, Any]:
    """Parse a SUMMA fileManager.txt (offline)."""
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
        if line.startswith("!"):
            comments += 1
            continue
        if "=" in line:
            key, _, value = line.partition("=")
            key = _text(key, 80)
            value = _text(value, 400)
            if not key:
                warnings.append(f"empty key: {line[:60]}")
                continue
            settings[key] = value
        else:
            warnings.append(f"unparsed line: {line[:60]}")
    missing = [key for key in REQUIRED_KEYS if key not in settings]
    return {"ok": True, "settings": settings, "count": len(settings),
            "missing_required": missing, "comments": comments,
            "warnings": warnings[:20]}


def info() -> Dict[str, Any]:
    return {
        "number": 309,
        "name": "SUMMA (fileManager)",
        "repo": REPO,
        "list_url": LIST_URL,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["parse_filemanager", "info"],
        "native_tools": ["summa_filemanager", "summa_info"],
        "required_keys": list(REQUIRED_KEYS),
        "note": "independent config parser; GPL-3.0 code not copied",
    }


def tool_filemanager(payload: str) -> Dict[str, Any]:
    return parse_filemanager(payload)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "REQUIRED_KEYS", "parse_filemanager", "info",
           "tool_filemanager", "tool_info"]
