"""slic3r/Slic3r integration for OKTIMAS.

slic3r/Slic3r (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/slic3r/Slic3r

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SLIC3R_SLIC3R_URL',)
_SLIC3R_SLIC3R_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SLIC3R_SLIC3R_ENDPOINT = _val
        break
_SLIC3R_SLIC3R_AVAILABLE = bool(_SLIC3R_SLIC3R_ENDPOINT)
_SLIC3R_SLIC3R_IMPORT_ERROR = None if _SLIC3R_SLIC3R_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the slic3r/Slic3r adapter"
)


_logger = logging.getLogger("oktimas.slic3r_slic3r")


def is_slic3r_slic3r_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SLIC3R_SLIC3R_AVAILABLE


def slic3r_slic3r_memory_add(text: str, namespace: str = "slic3r_slic3r") -> str:
    """Store a note in the OKTIMAS memory layer under the slic3r/Slic3r namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def slic3r_slic3r_memory_search(query: str, namespace: str = "slic3r_slic3r", k: int = 3) -> list:
    """Search OKTIMAS memory for slic3r/Slic3r notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def slic3r_slic3r_get_info() -> dict:
    """Return slic3r/Slic3r integration info for discovery/registry."""
    return {
        "name": "slic3r/Slic3r",
        "repo": "https://github.com/slic3r/Slic3r",
        "license": "unverified",
        "kind": "adapter",
        "available": _SLIC3R_SLIC3R_AVAILABLE,
        "load_error": _SLIC3R_SLIC3R_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_slic3r_slic3r_available",
            "slic3r_slic3r_memory_add",
            "slic3r_slic3r_memory_search",
        ],
    }


__all__ = [
    "is_slic3r_slic3r_available",
    "slic3r_slic3r_memory_add",
    "slic3r_slic3r_memory_search",
    "slic3r_slic3r_get_info",
]

if _SLIC3R_SLIC3R_AVAILABLE:
    _logger.info("slic3r/Slic3r adapter configured")
else:
    _logger.debug("slic3r/Slic3r adapter not configured")
